"""Evaluate wrongkeys on the development set (and on a blind set if present).

Run from the repository root:

    PYTHONPATH=src python bench/run.py

Reported numbers
----------------
detection precision / recall   detect(text).mistyped against "was this item mistyped"
exact repair                   fix(mistyped) == the intended text, character for character
wrong repair                   fix(mistyped) changed the text but not into the intended text
wrongly changed                fix(correct) != correct  (the most important number)

A naive baseline is evaluated the same way: "if the text is ASCII and no word
of it is in the English word list, remap everything to the layout whose word
list matches most words; if it is in another script and no word is in that
language's list, remap everything to English".

Blind set
---------
If ``bench/blind.py`` exists it is evaluated too.  It may provide either

* ``mistyped_items()`` and ``correct_items()`` like ``bench/dataset.py``, or
* ``MISTYPED``: a list of ``(typed_text, intended_text)`` pairs or of dicts
  with keys ``text`` and ``expected`` (optional ``lang``, ``typed``), and
  ``CORRECT``: a list of strings (or dicts with ``text`` and optional
  ``category``) that must be left alone.

If the file is absent the blind evaluation is skipped.
"""

from __future__ import annotations

import importlib.util
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))

from wrongkeys import convert, detect, fix  # noqa: E402
from wrongkeys.models import LANGUAGE_CODES, get_language  # noqa: E402

BUCKETS = ("1 word", "2-3 words", "4+ words")


def _bucket(text: str) -> str:
    n = len(text.split())
    return "1 word" if n == 1 else "2-3 words" if n <= 3 else "4+ words"


# --------------------------------------------------------------------------
# Naive baseline
# --------------------------------------------------------------------------
def _hits(lang: str, text: str) -> int:
    language = get_language(lang)
    return sum(1 for word in language._runs(language.normalize(text)) if word in language.words)


def baseline_fix(text: str) -> str:
    if not any(ch.isalpha() for ch in text):
        return text
    if text.isascii():
        if _hits("en", text):
            return text
        best, best_hits = "ar", -1
        for dst in ("ar", "he", "ru", "uk", "el"):
            hits = _hits(dst, convert(text, "en", dst))
            if hits > best_hits:
                best, best_hits = dst, hits
        return convert(text, "en", best)
    counts = {}
    for lang in LANGUAGE_CODES:
        if lang == "en":
            continue
        language = get_language(lang)
        counts[lang] = sum(1 for ch in language.normalize(text) if ch in language.letters and ch != "'")
    lang = max(counts, key=counts.get)
    if counts[lang] == 0:
        return text
    if lang in ("ru", "uk"):
        lang = "uk" if any(ch in "іїєґІЇЄҐ" for ch in text) else "ru"
    if _hits(lang, text):
        return text
    return convert(text, lang, "en")


def baseline_detect(text: str) -> bool:
    return baseline_fix(text) != text


# --------------------------------------------------------------------------
# Evaluation
# --------------------------------------------------------------------------
def _pct(a: int, b: int) -> str:
    return "   n/a" if b == 0 else f"{100.0 * a / b:5.1f}%"


def _evaluate(mistyped: list[dict], correct: list[dict], detect_fn, fix_fn) -> dict:
    rows_m = []
    for item in mistyped:
        fixed = fix_fn(item["text"])
        rows_m.append({
            **item,
            "bucket": item.get("bucket") or _bucket(item["expected"]),
            "flag": detect_fn(item["text"]),
            "exact": fixed == item["expected"],
            "changed": fixed != item["text"],
            "fixed": fixed,
        })
    rows_c = []
    for item in correct:
        fixed = fix_fn(item["text"])
        rows_c.append({
            **item,
            "bucket": item.get("bucket") or _bucket(item["text"]),
            "flag": detect_fn(item["text"]),
            "changed": fixed != item["text"],
            "fixed": fixed,
        })
    return {"mistyped": rows_m, "correct": rows_c}


def _summary(rows_m: list[dict], rows_c: list[dict]) -> str:
    tp = sum(r["flag"] for r in rows_m)
    fp = sum(r["flag"] for r in rows_c)
    exact = sum(r["exact"] for r in rows_m)
    wrong = sum(r["changed"] and not r["exact"] for r in rows_m)
    changed = sum(r["changed"] for r in rows_c)
    return (f"{len(rows_m):5d} {len(rows_c):5d}  {_pct(tp, tp + fp)}  {_pct(tp, len(rows_m))}  "
            f"{_pct(exact, len(rows_m))}  {_pct(wrong, len(rows_m))}  {_pct(changed, len(rows_c))}"
            f"  ({changed}/{len(rows_c)})")


HEADER = (f"{'':24s} {'n_mis':>5s} {'n_ok':>5s}  {'prec':>6s}  {'recall':>6s}  {'exact':>6s}  "
          f"{'wrong':>6s}  {'wrongly changed':>15s}")


def _report(title: str, result: dict, show_errors: int) -> None:
    rows_m, rows_c = result["mistyped"], result["correct"]
    print(f"\n== {title} ==")
    print(HEADER)
    print(f"{'all':24s} {_summary(rows_m, rows_c)}")

    print("-- by length (words in the intended / correct text)")
    for b in BUCKETS:
        print(f"{b:24s} {_summary([r for r in rows_m if r['bucket'] == b], [r for r in rows_c if r['bucket'] == b])}")

    langs = sorted({r["lang"] for r in rows_m if r.get("lang")})
    if langs:
        print("-- by intended language (correct column: correct text in that language)")
        for lang in langs:
            ms = [r for r in rows_m if r.get("lang") == lang]
            cs = [r for r in rows_c if r.get("category") == "correct " + lang]
            print(f"{lang:24s} {_summary(ms, cs)}")
        print("-- by intended language and length: exact repair / wrongly changed")
        for lang in langs:
            cells = []
            for b in BUCKETS:
                ms = [r for r in rows_m if r.get("lang") == lang and r["bucket"] == b]
                cs = [r for r in rows_c if r.get("category") == "correct " + lang and r["bucket"] == b]
                cells.append(f"{b}: {_pct(sum(r['exact'] for r in ms), len(ms))} / "
                             f"{_pct(sum(r['changed'] for r in cs), len(cs))}")
            print(f"{lang:24s} " + "   ".join(cells))
        typed = sorted({r["typed"] for r in rows_m if r.get("lang") == "en" and r.get("typed")})
        if typed:
            print("-- English typed on another layout, by layout: exact repair")
            print("   " + "   ".join(
                f"{t}: {_pct(sum(r['exact'] for r in rows_m if r.get('lang') == 'en' and r['typed'] == t), sum(1 for r in rows_m if r.get('lang') == 'en' and r['typed'] == t))}"
                for t in typed))

    categories = sorted({r.get("category", "") for r in rows_c if not r.get("category", "").startswith("correct ")})
    categories = [c for c in categories if c]
    if categories:
        print("-- leave-alone categories: wrongly changed")
        for category in categories:
            cs = [r for r in rows_c if r.get("category") == category]
            changed = sum(r["changed"] for r in cs)
            print(f"{category:24s} {_pct(changed, len(cs))}  ({changed}/{len(cs)})")

    if show_errors:
        bad = [r for r in rows_c if r["changed"]]
        if bad:
            print(f"-- correct text wrongly changed (showing up to {show_errors})")
            for r in bad[:show_errors]:
                print(f"   {r['text']!r} -> {r['fixed']!r}")
        missed = [r for r in rows_m if not r["exact"]]
        if missed:
            print(f"-- mistyped text not repaired exactly (showing up to {show_errors} of {len(missed)})")
            for r in missed[:show_errors]:
                print(f"   {r['text']!r} -> {r['fixed']!r}   wanted {r['expected']!r}")


def _vocabulary_overlap(mistyped: list[dict]) -> None:
    print("\n== share of development-set words that are in the built-in word lists ==")
    seen: dict[str, set] = {}
    for item in mistyped:
        lang = item.get("lang")
        if not lang:
            continue
        language = get_language(lang)
        seen.setdefault(lang, set()).update(language._runs(language.normalize(item["expected"])))
    for lang in sorted(seen):
        language = get_language(lang)
        words = seen[lang]
        known = sum(1 for w in words if w in language.words)
        print(f"{lang}: {known}/{len(words)} distinct words ({_pct(known, len(words)).strip()})")
    print("High overlap means the development set flatters the tool; see README.")


def _stdlib_prose_check(show_errors: int) -> None:
    """Run fix() over the English help text that ships with Python.

    ``pydoc_data.topics`` is part of the standard library, so this needs no
    download.  It is technical prose with many code fragments, written by
    people who never saw this project, and none of it should be changed.
    """
    print()
    print("== extra check: English help text from the standard library (pydoc_data.topics) ==")
    try:
        from pydoc_data import topics
        source = topics.topics
        text = " \n ".join(source.values()) if isinstance(source, dict) else str(source)
    except Exception as exc:  # the module is optional in some distributions
        print(f"not available ({exc.__class__.__name__}); skipped.")
        return
    lines = [line.strip() for line in text.splitlines() if any(ch.isalpha() for ch in line)]
    changed = [(line, fix(line)) for line in lines]
    changed = [(a, b) for a, b in changed if a != b]
    words = set()
    for line in lines:
        for word in line.split():
            word = word.strip(".,;:!?()\"'")
            if word.isalpha() and word.isascii():
                words.add(word)
    changed_words = [w for w in sorted(words) if fix(w) != w]
    print(f"lines wrongly changed:          {len(changed)}/{len(lines)} ({100.0 * len(changed) / max(1, len(lines)):.2f}%)")
    print(f"distinct words wrongly changed: {len(changed_words)}/{len(words)} "
          f"({100.0 * len(changed_words) / max(1, len(words)):.2f}%)")
    for before, after in changed[:show_errors]:
        diff = [(a, b) for a, b in zip(before.split(), after.split()) if a != b]
        print(f"   {diff}")


def _load_blind():
    path = os.path.join(HERE, "blind.py")
    if not os.path.exists(path):
        return None
    spec = importlib.util.spec_from_file_location("blind", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    def as_mistyped(raw) -> list[dict]:
        items = []
        for entry in raw:
            if isinstance(entry, dict):
                items.append(dict(entry))
            else:
                items.append({"text": entry[0], "expected": entry[1]})
        return items

    def as_correct(raw) -> list[dict]:
        items = []
        if isinstance(raw, dict):
            for category, texts in raw.items():
                items.extend({"text": t, "category": category} for t in texts)
            return items
        for entry in raw:
            items.append(dict(entry) if isinstance(entry, dict) else {"text": entry, "category": "blind"})
        return items

    if hasattr(module, "mistyped_items") and hasattr(module, "correct_items"):
        return as_mistyped(module.mistyped_items()), as_correct(module.correct_items())
    mistyped = getattr(module, "MISTYPED", None)
    correct = getattr(module, "CORRECT", None)
    if correct is None:
        correct = getattr(module, "LEAVE_ALONE", None)
    if mistyped is None or correct is None:
        print("\nbench/blind.py found but it defines neither mistyped_items()/correct_items() "
              "nor MISTYPED/CORRECT; skipped.")
        return None
    return as_mistyped(mistyped), as_correct(correct)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass
    show_errors = 0
    if "--errors" in argv:
        position = argv.index("--errors")
        show_errors = int(argv[position + 1]) if position + 1 < len(argv) else 30

    import dataset

    mistyped, correct = dataset.mistyped_items(), dataset.correct_items()
    start = time.time()
    print(f"development set: {len(mistyped)} mistyped items, {len(correct)} correct items")
    print("Columns: prec/recall = detect(); exact/wrong = fix() on mistyped items; "
          "wrongly changed = fix() on correct items.")
    _report("wrongkeys, development set", _evaluate(mistyped, correct, lambda t: detect(t).mistyped, fix), show_errors)
    _report("naive baseline, development set", _evaluate(mistyped, correct, baseline_detect, baseline_fix), 0)
    _vocabulary_overlap(mistyped)
    _stdlib_prose_check(show_errors)

    blind = _load_blind()
    if blind is None:
        if not os.path.exists(os.path.join(HERE, "blind.py")):
            print("\nbench/blind.py not found: blind evaluation skipped.")
    else:
        b_mistyped, b_correct = blind
        print(f"\nblind set: {len(b_mistyped)} mistyped items, {len(b_correct)} correct items")
        _report("wrongkeys, blind set", _evaluate(b_mistyped, b_correct, lambda t: detect(t).mistyped, fix),
                show_errors)
        _report("naive baseline, blind set", _evaluate(b_mistyped, b_correct, baseline_detect, baseline_fix), 0)
    print(f"\nelapsed: {time.time() - start:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
