"""Small built-in language models used to judge how plausible a piece of text is.

For each language there is

* a word list (a few hundred common words, names and the words of about
  forty sample sentences, all written by hand for this project), and
* a character trigram model with Witten-Bell backoff trained on that same
  material.

``analyze(lang, text)`` returns a score in nats: the log-likelihood of the
letters under the trigram model minus their log-likelihood under a uniform
distribution over the alphabet, plus a bonus for dictionary words and
penalties for characters that do not belong.  Positive means "looks like this
language", negative means "looks like noise".  The models are tiny, so the
score is a rough signal, not a probability.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache

from .data import ar as _ar
from .data import el as _el
from .data import en as _en
from .data import he as _he
from .data import ru as _ru
from .data import uk as _uk

# Score penalties (nats).
FOREIGN_PENALTY = 2.5    # a character that is neither a letter of the language nor ordinary punctuation
INTERNAL_PENALTY = 2.5   # ; : , ! ? glued between two letters, e.g. "ugd;l", or glued in front of a word
SYMBOL_PENALTY = 0.75    # an ASCII symbol such as ^ * [ ] { } < > | ~ # $ & @ + = /
DICT_BONUS_BASE = 1.0
DICT_BONUS_PER_CHAR = 1.0
DICT_BONUS_MAX = 6.0
PARTIAL_HIT_FACTOR = 0.5  # word recognised only after stripping a prefix/suffix

_NEUTRAL = set(" \t\r\n.,!?;:'\"()-\u2013\u2014\u2026\u00ab\u00bb\u201c\u201d\u201e\u2018\u2019"
               "\u060c\u061b\u061f\u05be\u05f3\u05f4\u00b7\u037e0123456789%")
_INTERNAL = set(";:,!?\u060c\u061b\u061f")
_APOSTROPHES = "\u2019\u02bc\u2018"

_AR_MARKS = set("\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652")
_TATWEEL = "\u0640"
_BAD = "\x00"  # stands for a misplaced mark; always penalised

_GREEK_FOLD = str.maketrans("άέήίόύώϊϋΐΰ", "αεηιουωιυιυ")
_AR_FOLD = str.maketrans("أإآٱ", "اااا")


def _norm_en(text: str) -> str:
    return text.lower().replace("’", "'")


def _norm_ru(text: str) -> str:
    return text.lower().replace("ё", "е")


def _norm_uk(text: str) -> str:
    text = text.lower()
    for ch in _APOSTROPHES:
        text = text.replace(ch, "'")
    return text


def _norm_el(text: str) -> str:
    return text.lower().translate(_GREEK_FOLD)


def _norm_he(text: str) -> str:
    return text


def _norm_ar(text: str) -> str:
    """Fold alef forms and drop diacritics that sit where a diacritic can sit."""
    text = text.translate(_AR_FOLD)
    if not (_AR_MARKS & set(text)) and _TATWEEL not in text:
        return text
    letters = set(_ar.ALPHABET)
    out: list[str] = []
    run = 0  # consecutive marks
    prev_letter = False
    for ch in text:
        if ch in _AR_MARKS:
            run += 1
            if not prev_letter or run > 2:
                out.append(_BAD)
            continue
        if ch == _TATWEEL:
            if not prev_letter:
                out.append(_BAD)
            continue
        run = 0
        prev_letter = ch in letters
        out.append(ch)
    return "".join(out)


class CharModel:
    """Character trigram model with Witten-Bell interpolated backoff."""

    def __init__(self, alphabet: str, words: list[str]):
        self.size = len(alphabet) + 1  # letters plus end-of-word
        self.uni: Counter = Counter()
        self.bi: dict[str, Counter] = defaultdict(Counter)
        self.tri: dict[str, Counter] = defaultdict(Counter)
        for word in words:
            padded = "^^" + word + "$"
            for i in range(2, len(padded)):
                ch = padded[i]
                self.uni[ch] += 1
                self.bi[padded[i - 1]][ch] += 1
                self.tri[padded[i - 2:i]][ch] += 1
        self.total = sum(self.uni.values())
        self.bi_totals = {ctx: sum(c.values()) for ctx, c in self.bi.items()}
        self.tri_totals = {ctx: sum(c.values()) for ctx, c in self.tri.items()}

    def prob(self, a: str, b: str, c: str) -> float:
        p = 1.0 / self.size
        types = len(self.uni)
        p = (self.uni.get(c, 0) + types * p) / (self.total + types)
        ctx = self.bi.get(b)
        if ctx:
            p = (ctx.get(c, 0) + len(ctx) * p) / (self.bi_totals[b] + len(ctx))
        ctx = self.tri.get(a + b)
        if ctx:
            p = (ctx.get(c, 0) + len(ctx) * p) / (self.tri_totals[a + b] + len(ctx))
        return p

    def llr(self, word: str) -> float:
        """Log-likelihood ratio of ``word`` against uniform letters, in nats."""
        padded = "^^" + word + "$"
        log_size = math.log(self.size)
        total = 0.0
        for i in range(2, len(padded)):
            total += math.log(self.prob(padded[i - 2], padded[i - 1], padded[i])) + log_size
        return total


@dataclass(frozen=True)
class Analysis:
    score: float      # plausibility in nats (see module docstring)
    letters: int      # letters of the language found in the text
    words: int        # letter runs
    dict_words: int   # letter runs recognised by the word list (fully or after affix stripping)


_AR_PREFIXES = ("وال", "بال", "كال", "فال", "لل", "ال", "و", "ف", "ب", "ل", "ك", "س")
_AR_SUFFIXES = ("هما", "كما", "ها", "هم", "هن", "كم", "نا", "ون", "ين", "ات", "ان", "وا", "ة", "ه", "ك", "ي", "ا", "ت")
_HE_PREFIXES = ("וה", "שה", "כש", "מה", "וב", "ול", "ה", "ו", "ב", "ל", "מ", "ש", "כ")
_HE_SUFFIXES = ("ים", "ות", "ה", "י", "ת")
_EN_SUFFIXES = ("'s", "ing", "ed", "es", "ly", "er", "s", "d")


class Language:
    def __init__(self, code: str, data, normalize, prefixes=(), suffixes=(), apostrophe=False):
        self.code = code
        self.normalize = normalize
        self.alphabet = data.ALPHABET
        self.letters = frozenset(data.ALPHABET)
        self.apostrophe = apostrophe
        self.prefixes = prefixes
        self.suffixes = suffixes
        tokens: list[str] = []
        for source in (data.WORDS, getattr(data, "MORE_WORDS", ""), data.NAMES, data.SENTENCES):
            tokens.extend(self._runs(normalize(source)))
        self.words = frozenset(tokens)
        self.model = CharModel(self.alphabet, tokens)

    def _is_letter(self, text: str, i: int) -> bool:
        ch = text[i]
        if ch not in self.letters:
            return False
        if ch == "'":
            return 0 < i < len(text) - 1 and text[i - 1] in self.letters and text[i - 1] != "'" \
                and text[i + 1] in self.letters and text[i + 1] != "'"
        return True

    def _runs(self, text: str) -> list[str]:
        runs, start = [], None
        for i in range(len(text)):
            if self._is_letter(text, i):
                if start is None:
                    start = i
            elif start is not None:
                runs.append(text[start:i])
                start = None
        if start is not None:
            runs.append(text[start:])
        return runs

    def known(self, word: str) -> float:
        """1.0 for a listed word, 0.5 for a listed word plus one common affix, else 0."""
        if word in self.words:
            return 1.0
        for prefix in self.prefixes:
            if word.startswith(prefix) and len(word) - len(prefix) >= 3 and word[len(prefix):] in self.words:
                return PARTIAL_HIT_FACTOR
        for suffix in self.suffixes:
            if word.endswith(suffix) and len(word) - len(suffix) >= 3 and word[:-len(suffix)] in self.words:
                return PARTIAL_HIT_FACTOR
        return 0.0

    @lru_cache(maxsize=50000)
    def word_score(self, word: str) -> tuple[float, bool]:
        score = self.model.llr(word)
        hit = self.known(word)
        if hit:
            score += hit * min(DICT_BONUS_MAX, DICT_BONUS_BASE + DICT_BONUS_PER_CHAR * len(word))
        return score, bool(hit)

    def analyze(self, text: str) -> Analysis:
        text = self.normalize(text)
        score = 0.0
        letters = words = dict_words = 0
        n = len(text)
        i = 0
        while i < n:
            if self._is_letter(text, i) or text[i].isalpha():
                # A run of letters.  If it contains letters of another script
                # (Latin capitals inside Hebrew, a Ukrainian letter inside
                # Russian) it is not a word of this language at all.
                j = i
                foreign = 0
                while j < n and (self._is_letter(text, j) or text[j].isalpha()):
                    foreign += not self._is_letter(text, j)
                    j += 1
                words += 1
                if foreign:
                    score -= FOREIGN_PENALTY * foreign
                    letters += (j - i) - foreign
                else:
                    word_score, hit = self.word_score(text[i:j])
                    score += word_score
                    letters += j - i
                    dict_words += hit
                i = j
                continue
            ch = text[i]
            if ch in _NEUTRAL or ch.isspace():
                # Sentence punctuation is followed by a space in ordinary text.
                if ch in _INTERNAL and i < n - 1 and text[i + 1] in self.letters:
                    score -= INTERNAL_PENALTY
            elif ch.isascii():
                score -= SYMBOL_PENALTY
            else:
                score -= FOREIGN_PENALTY
            i += 1
        return Analysis(score, letters, words, dict_words)


@lru_cache(maxsize=None)
def get_language(code: str) -> Language:
    if code == "en":
        return Language("en", _en, _norm_en, suffixes=_EN_SUFFIXES, apostrophe=True)
    if code == "ru":
        return Language("ru", _ru, _norm_ru)
    if code == "uk":
        return Language("uk", _uk, _norm_uk, apostrophe=True)
    if code == "el":
        return Language("el", _el, _norm_el)
    if code == "he":
        return Language("he", _he, _norm_he, prefixes=_HE_PREFIXES, suffixes=_HE_SUFFIXES)
    if code == "ar":
        return Language("ar", _ar, _norm_ar, prefixes=_AR_PREFIXES, suffixes=_AR_SUFFIXES)
    raise ValueError(f"no language model for {code!r}")


LANGUAGE_CODES = ("en", "ar", "he", "ru", "uk", "el")


def analyze(lang: str, text: str) -> Analysis:
    """Plausibility of ``text`` as language ``lang``."""
    return get_language(lang).analyze(text)
