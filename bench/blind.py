"""Blind set for wrongkeys.

The phrases, the leave-alone items and the hand-typed pairs in
``blind_data.py`` were written by someone who never saw the package, its word
lists or the development set.  This file only turns them into the shape
``bench/run.py`` expects.  It was run once; the engine was not changed
afterwards.

MISTYPED has two parts:

* every phrase remapped with ``wrongkeys.convert`` (non-English phrases as
  typed on the US layout; English phrases as typed on one of the five other
  layouts, in rotation), and
* the HAND pairs, where the author worked out the mistyped text key by key
  from their own knowledge of the layouts.  These also test the layout tables.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from blind_data import CORRECT as _CORRECT, HAND, PHRASES  # noqa: E402
from wrongkeys import convert  # noqa: E402

OTHERS = ("ar", "he", "ru", "uk", "el")


def mistyped_items() -> list[dict]:
    items = []
    n = 0
    for entry in PHRASES:
        lang, text = entry["lang"], entry["text"]
        if lang == "en":
            typed_on = OTHERS[n % len(OTHERS)]
            n += 1
        else:
            typed_on = "en"
        items.append({"text": convert(text, lang, typed_on), "expected": text, "lang": lang, "typed": typed_on})
    return items


def hand_items() -> list[dict]:
    return [{"text": h["typed"], "expected": h["intended"], "lang": h["lang"]} for h in HAND]


def correct_items() -> list[dict]:
    items = [dict(c) for c in _CORRECT]
    items.extend({"text": p["text"], "category": "phrase-" + p["lang"]} for p in PHRASES)
    return items
