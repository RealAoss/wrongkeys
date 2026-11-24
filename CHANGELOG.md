# Changelog

## 0.1.0 - 2026-11-24

First version.

- Layout tables for English (US QWERTY), Arabic (101), Hebrew (SI-1452),
  Russian (ЙЦУКЕН), Ukrainian and Greek, as used on Windows / PC keyboards.
  Keys the tables are not sure about are listed in the source and printed by
  `wrongkeys layouts`.
- `convert(text, src, dst)`: deterministic remap between any two layouts,
  with Shift, the two-character Arabic lam-alef keys and the Greek accent
  dead keys. `conversions()` lists the alternative readings of lam-alef.
- `detect(text)`: decides whether a text as a whole was typed on the wrong
  layout, using built-in word lists and character trigram models.
- `fix(text)`: repairs mistyped runs inside a text and leaves URLs, e-mail
  addresses, handles, numbers and code alone.
- Command line: `wrongkeys fix | convert | detect | layouts`, UTF-8 input and
  output on every platform.
- Development set and benchmark in `bench/`, with a naive baseline. A blind
  set written without access to the package (`bench/blind.py`,
  `bench/blind_data.py`) was run once: detection precision 99.6%, recall
  90.8%, 3 of 1180 correct texts wrongly changed.

Known limits are listed in the README: short text, small models, Mac
layouts, uncertain keys on shifted layers, only pairs that involve English.
