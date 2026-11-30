"""Detection and repair of text typed with the wrong keyboard layout.

The idea: a piece of text is "mistyped" when it is implausible as written
and becomes plausible after remapping its keys to another layout.  Both
plausibilities come from the small models in ``models.py``.

Two entry points share the same per-token evidence:

* ``detect(text)`` judges the text as a whole (one layout mistake or none).
* ``fix(text)`` runs a Viterbi pass over the tokens, so a sentence can be
  partly left alone and partly remapped.

All thresholds below were tuned by hand on the development set in
``bench/dataset.py``.  They are not derived from real-world data.
"""

from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass
from functools import lru_cache

from .convert import conversions
from .layouts import LAYOUTS
from .models import LANGUAGE_CODES, Analysis, get_language

# (typed layout, intended layout).  Only pairs that involve English.
PAIRS: tuple[tuple[str, str], ...] = tuple(
    [("en", code) for code in LANGUAGE_CODES if code != "en"]
    + [(code, "en") for code in LANGUAGE_CODES if code != "en"]
)

# --- tunable constants (nats unless noted) ---------------------------------
SEGMENT_PENALTY = 6.0     # evidence needed before any run of tokens is remapped
EDGE_PENALTY = 4.0        # extra evidence needed for a run to start or stop in the middle of a line
MIN_LETTERS = 4           # a remapped run needs this many letters in words of three or more letters
SHORT_LETTERS = 6         # runs shorter than this need a dictionary word in the result
MIN_AVG = 0.0             # the result must score at least this much per letter ...
MIN_AVG_DICT = -0.3       # ... or this much if it contains at least one listed word
NO_DICT_EXTRA = 5.0       # extra evidence required when the result contains no listed word
SINGLE_KEY_PRIOR = 2.0    # Arabic lam-alef: prefer "one key" over "two keys" unless the score disagrees
CONFIDENCE_SCALE = 10.0   # margin (nats) -> confidence = 1 - exp(-margin / scale)
# Extra evidence required for specific pairs.  The Greek layout is nearly
# phonetic, so Latin words turn into Greek-looking strings (and back) easily.
PAIR_PENALTY: dict[tuple[str, str], float] = {("en", "el"): 6.0, ("el", "en"): 3.0}

_KEEP = ("", "")

_TLDS = (
    "com org net edu gov io dev app ai co me info biz tv uk us de fr es it nl pl ru ua il gr sa eg ae jo lb "
    "cn jp in br ca au ch se no fi eu xyz site online tech"
).split()
_EXTENSIONS = (
    "py js ts jsx tsx html htm css json xml yml yaml toml ini cfg md txt csv pdf doc docx xls xlsx ppt pptx "
    "png jpg jpeg gif svg mp3 mp4 zip tar gz exe dll sh bat ps1 cpp hpp cs java rb go rs php sql log"
).split()
_URL_RE = re.compile(r"^(?:[a-z][a-z0-9+.\-]*://\S+|www\.\S+)$", re.IGNORECASE)
_DOMAIN_RE = re.compile(
    r"^[a-z0-9_\-]{2,}(?:\.[a-z0-9_\-]+)*\.(?:%s)(?:[/:?#]\S*)?$" % "|".join(_TLDS + _EXTENSIONS), re.IGNORECASE
)
_EMAIL_RE = re.compile(r"^[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+$", re.ASCII)
# Internationalised top-level domains (in their native script) for the
# scripts the package handles, plus a few common ones elsewhere.  A
# non-ASCII token counts as a domain only if it ends in one of these or in
# an ASCII TLD from ``_TLDS``; file extensions do not count for such tokens.
_IDN_TLDS = (
    # Cyrillic
    "рф рус москва онлайн сайт орг ком дети укр срб бел бг мкд мон қаз ею "
    # Greek
    "ελ ευ "
    # Hebrew
    "ישראל קום "
    # Arabic script
    "السعودية امارات مصر الاردن فلسطين المغرب الجزائر تونس قطر عمان البحرين سورية "
    "عراق السودان ليبيا يمن موريتانيا بھارت ایران پاکستان كوم شبكة موقع "
    # CJK and others
    "中国 中國 香港 台湾 台灣 新加坡 公司 网络 在线 한국 みんな コム ไทย"
).split()
_LABEL = r"[^\W_](?:[^\W_]|-)*"  # letters and digits of any script, inner hyphens
_IDN_DOMAIN_RE = re.compile(
    r"^[^\W_](?:[^\W_]|-)+(?:\.%s)*\.(?:%s)(?:[/:?#]\S*)?$" % (_LABEL, "|".join(map(re.escape, _IDN_TLDS + _TLDS))),
    re.IGNORECASE,
)
_IDN_EMAIL_RE = re.compile(r"^[\w.+\-]+@(\S+)$")
_HANDLE_RE = re.compile(r"^[@#][A-Za-z0-9_]+$")
_CODE_RE = re.compile(
    r"_|=|\\|\(\)|\{\}|->|::|\|\||</|/>|[A-Za-z0-9]\(|^--?[A-Za-z]|^[A-Za-z]:[\\/]|^~/|^\.{1,2}/|/[\w.\-]+/"
)
_TRAILING = ".,;:!?)]}>\"'"
_LEADING = "([{<\"'"  # <ceo@abc.de> is an address in angle brackets
# Inline code: `...` or a fenced block.  The opening backtick must start a
# word and the closing one must end a word, because on several layouts the
# backtick key is a letter (Russian ё, Arabic ذ).
_SPAN_RE = re.compile(r"(```.*?```|(?<![^\s(\[{\"'])`[^`\n]+`(?![^\s.,;:!?)\]}\"']))", re.DOTALL)
_SPACE_RE = re.compile(r"(\s+)")


@dataclass(frozen=True)
class Guess:
    """Result of :func:`detect`.

    ``mistyped``      True if the whole text looks typed on the wrong layout.
    ``language``      intended language code if mistyped; otherwise the language
                      the text appears to be in as written (None if unknown).
    ``typed_layout``  layout that was active while typing (None if not mistyped).
    ``repaired``      the remapped text if mistyped, otherwise the input unchanged.
    ``confidence``    0..1, a monotone function of the score margin between the
                      best and second-best hypothesis.  Not a calibrated probability.
    ``runner_up``     second-best hypothesis: "keep" or a pair such as "en->ru".
    """

    mistyped: bool
    language: str | None
    typed_layout: str | None
    repaired: str
    confidence: float
    runner_up: str | None

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class _Token:
    text: str
    kind: str                        # "space", "protected" or "word"
    keep: float = 0.0                # plausibility as written
    keep_lang: str | None = None
    options: dict | None = None      # pair -> (repaired text, Analysis)


def is_protected(token: str) -> bool:
    """True for tokens that are never remapped: URLs, e-mail addresses,
    @handles and #tags, anything containing a digit, and things that look
    like code.

    Tokens with non-ASCII characters are protected only when they look like
    a web address: a URL with a scheme, a ``www.`` address, a domain such as
    ``яндекс.рф`` whose last label is a known top-level domain (in any
    script, see ``_IDN_TLDS``, or ASCII), or an e-mail address at such a
    domain.  Mistyped text that merely contains a period (``ю`` on the
    Russian layout is the ``.`` key) is not protected."""
    core = token.rstrip(_TRAILING).lstrip(_LEADING) or token
    if not token.isascii():
        return bool(_URL_RE.match(core) or _is_idn_domain(core))
    has_alpha = any(ch.isalpha() for ch in token)
    has_digit = any(ch.isdigit() for ch in token)
    if has_digit:
        return True  # plain numbers, dates, and mixed tokens such as "mp3" or "v2"
    if not has_alpha:
        return False
    if _URL_RE.match(core) or _DOMAIN_RE.match(core) or _EMAIL_RE.match(core):
        return True
    if _HANDLE_RE.match(core):
        return True
    return bool(_CODE_RE.search(token))


def _is_idn_domain(core: str) -> bool:
    """Domain (optionally with a path) or e-mail address with a known TLD."""
    if _IDN_DOMAIN_RE.match(core):
        return True
    email = _IDN_EMAIL_RE.match(core)
    return bool(email and "/" not in email.group(1) and _IDN_DOMAIN_RE.match(email.group(1)))


def _split(text: str) -> list[_Token]:
    tokens: list[_Token] = []
    for i, part in enumerate(_SPAN_RE.split(text)):
        if not part:
            continue
        if i % 2 == 1:
            tokens.append(_Token(part, "protected"))
            continue
        for j, piece in enumerate(_SPACE_RE.split(part)):
            if not piece:
                continue
            if j % 2 == 1:
                tokens.append(_Token(piece, "space"))
            elif is_protected(piece):
                tokens.append(_Token(piece, "protected"))
            else:
                tokens.append(_Token(piece, "word"))
    return tokens


def _has_letter_of(code: str, text: str) -> bool:
    language = get_language(code)
    return any(ch in language.letters and ch != "'" for ch in language.normalize(text))


_NUMBER_LIKE_RE = re.compile(r"^\d+(?:[:.,/\-]\d+)+[.,;:!?)]*$")


def _is_number_like(text: str, candidate: str) -> bool:
    """A word token with digits whose remap is a time, date or decimal number."""
    return any(ch.isdigit() for ch in text) and bool(_NUMBER_LIKE_RE.match(candidate))


@lru_cache(maxsize=20000)
def _evaluate(text: str) -> tuple[float, str | None, dict]:
    """Evidence for one word token: score as written, and each remap option."""
    keep, keep_lang = 0.0, None
    found = False
    for code in LANGUAGE_CODES:
        if not _has_letter_of(code, text):
            continue
        result = get_language(code).analyze(text)
        if not found or result.score > keep:
            keep, keep_lang, found = result.score, code, True

    options: dict = {}
    has_alpha = any(ch.isalpha() for ch in text)
    for src, dst in PAIRS:
        layout = LAYOUTS[src]
        if not all(layout.typeable(ch) for ch in text):
            continue
        if src != "en" and has_alpha and not _has_letter_of(src, text):
            # A word typed on a non-Latin layout must contain a letter of that script.
            continue
        target = get_language(dst)
        best: tuple[str, Analysis] | None = None
        best_rank = 0.0
        for index, candidate in enumerate(conversions(text, src, dst)):
            if candidate == text:
                continue
            result = target.analyze(candidate)
            rank = result.score + (SINGLE_KEY_PRIOR if index == 0 else 0.0)
            if best is None or rank > best_rank:
                best, best_rank = (candidate, result), rank
        if best is None:
            continue
        if best[1].letters == 0 and not _is_number_like(text, best[0]):
            # A remap without letters is kept only for a number such as a
            # time typed with a letter key in place of ":" (10Ж30 -> 10:30);
            # it rides along with its neighbours and is never evidence.
            continue
        if not has_alpha and best[1].letters != len(target.normalize(best[0])):
            # Pure punctuation such as "," is a candidate only if every key is a letter in the target.
            continue
        options[(src, dst)] = best
    return keep, keep_lang, options


def _prepare(text: str) -> list[_Token]:
    tokens = _split(text)
    for token in tokens:
        if token.kind == "word":
            token.keep, token.keep_lang, token.options = _evaluate(token.text)
    return tokens


def _accept(tokens: list[_Token], pair: tuple[str, str], whole: bool = False) -> tuple[bool, float]:
    """Decide whether remapping ``tokens`` with ``pair`` is justified.

    Returns (accepted, net gain in nats after the penalties).  With
    ``whole=True`` (used by detect) the remap is also rejected if it would
    badly damage any single word.
    """
    gain = score = worst = 0.0
    letters = solid = dict_words = 0
    for token in tokens:
        if token.kind != "word" or not token.options or pair not in token.options:
            continue
        result = token.options[pair][1]
        if result.letters < 2:
            # Single letters and bare punctuation ride along with their
            # neighbours but never count as evidence for a remap.
            gain += min(0.0, result.score - token.keep)
            continue
        gain += result.score - token.keep
        score += result.score
        letters += result.letters
        dict_words += result.dict_words
        if result.letters >= 3:
            solid += result.letters
        worst = min(worst, result.score - token.keep)
    net = gain - SEGMENT_PENALTY - PAIR_PENALTY.get(pair, 0.0)
    if whole and worst < -2.0 * EDGE_PENALTY:
        # Some word is much more plausible as written: the text is at most partly mistyped.
        return False, net
    if solid < MIN_LETTERS:
        return False, net
    if dict_words == 0:
        net -= NO_DICT_EXTRA
        if letters < SHORT_LETTERS:
            return False, net
    if score < (MIN_AVG_DICT if dict_words else MIN_AVG) * letters:
        return False, net
    return net > 0, net


def _apply(tokens: list[_Token], pair: tuple[str, str]) -> str:
    out = []
    for token in tokens:
        if token.kind == "word" and token.options and pair in token.options:
            out.append(token.options[pair][0])
        else:
            out.append(token.text)
    return "".join(out)


def _confidence(margin: float) -> float:
    return round(max(0.0, min(1.0, 1.0 - math.exp(-max(0.0, margin) / CONFIDENCE_SCALE))), 3)


def _label(pair: tuple[str, str]) -> str:
    return "keep" if pair == _KEEP else f"{pair[0]}->{pair[1]}"


def detect(text: str) -> Guess:
    """Judge whether ``text`` as a whole was typed on the wrong layout.

    When unsure the answer is "not mistyped".  For text that is only partly
    mistyped use :func:`fix`.
    """
    tokens = _prepare(text)
    words = [t for t in tokens if t.kind == "word"]

    # Language of the text as written: the one most characters score best in.
    votes: dict[str, float] = {}
    for token in words:
        if token.keep_lang:
            votes[token.keep_lang] = votes.get(token.keep_lang, 0.0) + len(token.text)
    as_written = max(votes, key=votes.get) if votes else None

    candidates = []  # (net gain, accepted, pair, repaired)
    for pair in PAIRS:
        if not any(token.options and pair in token.options for token in words):
            continue
        accepted, net = _accept(tokens, pair, whole=True)
        candidates.append((net, accepted, pair, _apply(tokens, pair)))
    candidates.sort(key=lambda item: item[0], reverse=True)

    winner = candidates[0] if candidates and candidates[0][1] else None
    if winner is None:
        # Nothing acceptable, or the top-scoring hypothesis failed a sanity check: leave it.
        best_other = candidates[0] if candidates else None
        margin = max(-best_other[0], 1.0) if best_other else SEGMENT_PENALTY
        return Guess(
            mistyped=False,
            language=as_written,
            typed_layout=None,
            repaired=text,
            confidence=_confidence(margin),
            runner_up=_label(best_other[2]) if best_other else None,
        )
    net, _, pair, repaired = winner
    # Runner-up: the best hypothesis that would give a different result.
    second_net, second_label = 0.0, "keep"
    for other in candidates[1:]:
        if other[3] == repaired:
            continue
        if other[0] > 0:
            second_net, second_label = other[0], _label(other[2])
        break
    return Guess(
        mistyped=True,
        language=pair[1],
        typed_layout=pair[0],
        repaired=repaired,
        confidence=_confidence(net - second_net),
        runner_up=second_label,
    )


def _viterbi(words: list[_Token]) -> list[tuple[str, str]]:
    """Best state per word token; a state is "keep" or one layout pair."""
    states = (_KEEP,) + PAIRS

    def emission(token: _Token, state: tuple[str, str]) -> float:
        if state != _KEEP and token.options and state in token.options:
            result = token.options[state][1]
            return result.score if result.letters >= 2 else min(result.score, token.keep)
        return token.keep

    def switch(a: tuple[str, str], b: tuple[str, str]) -> float:
        if a == b:
            return 0.0
        # Leaving "keep" or leaving a run in mid-line costs EDGE_PENALTY, so a
        # run prefers to extend to the ends of the line.
        cost = EDGE_PENALTY
        if b != _KEEP:
            cost += SEGMENT_PENALTY + PAIR_PENALTY.get(b, 0.0)
        return cost

    score = {s: (0.0 if s == _KEEP else -SEGMENT_PENALTY - PAIR_PENALTY.get(s, 0.0)) for s in states}
    back: list[dict] = []
    for index, token in enumerate(words):
        if index:
            new_score, pointers = {}, {}
            for s in states:
                prev = max(states, key=lambda p: score[p] - switch(p, s))
                new_score[s] = score[prev] - switch(prev, s)
                pointers[s] = prev
            score = new_score
            back.append(pointers)
        for s in states:
            score[s] += emission(token, s)
    last = max(states, key=lambda s: score[s])  # ending the line inside a run costs nothing
    path = [last]
    for pointers in reversed(back):
        path.append(pointers[path[-1]])
    path.reverse()
    return path


def fix(text: str) -> str:
    """Repair the parts of ``text`` that were typed on the wrong layout.

    Works token by token with context, line by line, so a sentence that is
    half right and half mistyped is handled.  Code spans and the tokens
    :func:`is_protected` accepts (URLs, domains, e-mail addresses, and for
    ASCII tokens also handles, numbers and code) are never changed.  Text that already
    looks right is returned unchanged; so is text the models are unsure about.
    """
    if not text or text.isspace():
        return text
    out_lines = []
    fenced = False
    for line in text.split("\n"):
        if line.count("```") % 2 == 1:
            fenced = not fenced
            out_lines.append(line)
        elif fenced:
            out_lines.append(line)
        # a line with ```...``` opened and closed on it is repaired around
        # the span, which _SPAN_RE protects
        else:
            out_lines.append(_fix_line(line))
    return "\n".join(out_lines)


def _fix_line(line: str) -> str:
    tokens = _prepare(line)
    words = [t for t in tokens if t.kind == "word"]
    if not words:
        return line
    path = _viterbi(words)
    state_of = {id(token): state for token, state in zip(words, path)}

    out: list[str] = []
    i, n = 0, len(tokens)
    while i < n:
        state = state_of.get(id(tokens[i]))
        if state is None or state == _KEEP:
            out.append(tokens[i].text)
            i += 1
            continue
        # Collect the run of word tokens in this state; spaces and protected
        # tokens between them ride along unchanged.
        j, last_word = i, i
        while j < n:
            other = state_of.get(id(tokens[j]))
            if other is not None:
                if other != state:
                    break
                last_word = j
            j += 1
        run = tokens[i:last_word + 1]
        accepted, _ = _accept(run, state)
        out.append(_apply(run, state) if accepted else "".join(t.text for t in run))
        i = last_word + 1
    return "".join(out)
