# Contributing

Corrections to a layout table are the most useful contribution, especially
for the keys listed as uncertain (`wrongkeys layouts` prints them). If you
have the keyboard in front of you, please say which operating system and
which layout variant you checked.

## Setup

No dependencies and nothing to build.

```
python -m unittest discover -s tests -v
PYTHONPATH=src python bench/run.py
```

On Windows PowerShell set the variable first: `$env:PYTHONPATH = "src"`.

## Correcting a key

1. Edit the row in `src/wrongkeys/layouts.py`. Rows are aligned with the US
   keys: number row, then the `q`, `a` and `z` rows, 13 + 13 + 11 + 10 keys,
   once without Shift and once with Shift.
2. If the key was listed in the layout's `unsure` notes, remove or reword the
   note, and update the table in the README.
3. Add or adjust a case in `tests/test_layouts.py` (`test_known_keys`).
4. Run the tests. The table is validated at import time: a wrong row length
   or a character that appears on two keys raises an error.

## Adding a layout

A layout needs four things.

1. **The key table** in `src/wrongkeys/layouts.py`. Call `_make(...)` with
   the unshifted and shifted rows and add the result to `LAYOUTS`.
   - A key that types more than one character is written as the placeholder
     `□` in the row and listed in `multi` (see the Arabic layout).
   - Dead keys go into `compose`, mapping the raw sequence (dead-key output
     followed by the base letter) to the composed character (see Greek).
   - Fill in `confidence`, `notes` and `unsure` honestly. Say which operating
     system the table describes. If you wrote a key from memory, list it.
   - Every character may appear on one key only. If the real layout repeats
     a character, keep one and mention the other in `notes`.
2. **Language data** in `src/wrongkeys/data/<code>.py`: `ALPHABET`, `WORDS`
   (a few hundred common words), `NAMES`, `SENTENCES` (a few dozen everyday
   sentences). Write them yourself. Do not paste from a corpus, a frequency
   list or any other source with its own licence.
3. **Registration** in `src/wrongkeys/models.py`: a normaliser if the script
   needs one (case folding, dropping accents or diacritics), an entry in
   `get_language` and in `LANGUAGE_CODES`. The layout pairs with English are
   derived from `LANGUAGE_CODES` automatically.
4. **Evaluation data and tests**: 200 phrases in `bench/dataset.py` in the
   same proportions as the existing languages (and add the code to `LANGS`),
   a round-trip sample in `tests/test_layouts.py`, a clear case and a
   leave-alone case in `tests/test_detect.py`, and an example in the README
   (README examples are executed by `tests/test_readme.py`).

Then run `bench/run.py` and compare with the numbers in the README. The
figure to watch is "correct text wrongly changed", for every language and
category, not just the new one: a new layout adds a new way for existing
text to be misread. If it is no longer zero on the development set, look at
the cases with `python bench/run.py --errors 50` before changing thresholds.

## Changing detection

The thresholds are constants at the top of `src/wrongkeys/engine.py` and
`src/wrongkeys/models.py`. They were tuned by hand on the development set.
When you change one, report the benchmark output before and after. Prefer a
change that leaves doubtful text alone over one that repairs a few more
cases: a wrong "fix" is worse than a missed one.

Please do not tune against `bench/blind.py` if one is present, and do not
copy its items into the development set or the word lists. Its value is that
the code has not seen it.

## Style

- Standard library only, Python 3.10 or newer.
- Plain wording in documentation; numbers only from an actual run.
- Examples must not contain personal data. Use common first names and
  `user@example.com`.
