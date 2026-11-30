# Changelog

## 0.1.4 - 2026-11-30

Bug fix.

- A time, date or decimal number inside a mistyped run is repaired with the
  words around it: `Ьууештп фе 10Ж30` becomes `Meeting at 10:30`, and
  `12ю50` becomes `12.50`. It was left as `10Ж30`. Such a number never counts
  as evidence on its own, so `10Ж30` alone, or next to text meant in Russian,
  stays as typed. Greek is not covered: there the `:` key is a dead key.
  Benchmark results are unchanged.

## 0.1.3 - 2026-11-30

Bug fixes.

- An e-mail address or URL in angle brackets (`<ceo@abc.de>`) is protected
  like one in parentheses. It could be remapped together with the mistyped
  words around it.
- A line with a ```` ``` ```` span that opens and closes on the same line is
  repaired around the span. The whole line was left unchanged.
- Package metadata lists Python 3.10 to 3.14 and links the browser demo; CI
  tests all five versions. Benchmark results are unchanged.

## 0.1.2 - 2026-11-30

Published on PyPI: `pip install wrongkeys`. No code changes; this release adds the
workflow that builds the package and uploads it from GitHub releases.

## 0.1.1 - 2026-11-29

Bug fixes.

- Command line: a UTF-8 byte order mark at the start of standard input
  (bytes `EF BB BF`, as written by Notepad and PowerShell) is now removed.
  Before, it stuck to the first word and blocked the repair, so
  `ghbdtn vbh` came back unchanged instead of `привет мир`. Output still
  never gets a byte order mark.
- `fix()` no longer remaps internationalised URLs and domains. Only ASCII
  tokens used to be protected, so `руддщ цщкдв яндекс.рф` became
  `hello world zyltrc/ha`. Now a non-ASCII token is left alone when it is a
  URL with a scheme, starts with `www.`, or is a domain (optionally with a
  path, or an e-mail address at one) whose last label is a known
  top-level domain: an ASCII one or an internationalised one such as `.рф`,
  `.укр`, `.срб`, `.ελ`, `.ישראל`, `.السعودية`, `.امارات`, `.مصر`. Text
  that merely contains a period is still repaired (`,f,eirf` -> `бабушка`,
  `руддщ.цщкдв` -> `hello/world`).
- README: the list of tokens that are never changed now says exactly what
  is protected (digits, handles and code-like tokens only for ASCII tokens).

Benchmark numbers (development and blind set) are unchanged by these fixes.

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
