"""Keyboard layout tables.

Every layout is described against the 47 character keys of a US ANSI keyboard
(number row, three letter rows; the space bar is not listed because it is the
same everywhere).  For each physical key a layout gives the text produced
without Shift and with Shift.

All tables were written from memory, not copied from a vendor file.  They
describe the default *Windows / PC* layouts.  Apple layouts differ and are not
covered.  AltGr (third level), Caps Lock and ISO-only keys are not modelled.

Confidence is recorded per layout in ``Layout.confidence`` and the individual
keys the author is not sure about are listed in ``Layout.unsure``.  Please
read those notes before relying on a shifted Arabic key or a Hebrew bracket.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Physical keys, identified by what they produce on US QWERTY.
_ROW_LENGTHS = (13, 13, 11, 10)
US_UNSHIFTED = "`1234567890-=" "qwertyuiop[]\\" "asdfghjkl;'" "zxcvbnm,./"
US_SHIFTED = "~!@#$%^&*()_+" "QWERTYUIOP{}|" 'ASDFGHJKL:"' "ZXCVBNM<>?"
KEY_COUNT = len(US_UNSHIFTED)

# Placeholder used inside a row string for a key that produces more than one
# character; the real output is supplied through ``multi``.
_MULTI = "\u25a1"


@dataclass(frozen=True, eq=False)
class Layout:
    """One keyboard layout.

    ``unshifted[i]`` / ``shifted[i]`` are the strings produced by physical key
    ``i`` (usually one character, two for the Arabic lam-alef keys).
    ``compose`` maps a dead-key sequence, as raw key output, to the composed
    character (Greek tonos + vowel).
    """

    code: str
    name: str
    unshifted: tuple[str, ...]
    shifted: tuple[str, ...]
    confidence: str
    notes: str
    unsure: tuple[tuple[str, str], ...] = ()
    compose: dict[str, str] = field(default_factory=dict)
    # Derived lookup tables.
    char_to_key: dict[str, tuple[int, bool]] = field(default_factory=dict)
    decompose: dict[str, str] = field(default_factory=dict)
    max_output_len: int = 1

    def output(self, key: int, shift: bool) -> str:
        return (self.shifted if shift else self.unshifted)[key]

    def typeable(self, ch: str) -> bool:
        """True if ``ch`` (one character) can be produced by this table."""
        if ch in self.char_to_key or ch in self.decompose:
            return True
        return any(ch in out for out in self.char_to_key if len(out) > 1)


def _expand(rows: tuple[str, ...], us: str, multi: dict[str, str], code: str) -> tuple[str, ...]:
    if tuple(len(r) for r in rows) != _ROW_LENGTHS:
        raise ValueError(f"layout {code}: row lengths {[len(r) for r in rows]} != {_ROW_LENGTHS}")
    out = []
    for us_char, ch in zip(us, "".join(rows)):
        if ch == _MULTI:
            if us_char not in multi:
                raise ValueError(f"layout {code}: no multi-character output given for key {us_char!r}")
            out.append(multi[us_char])
        else:
            out.append(ch)
    return tuple(out)


def _make(
    code: str,
    name: str,
    unshifted: tuple[str, ...],
    shifted: tuple[str, ...],
    *,
    confidence: str,
    notes: str,
    unsure: tuple[tuple[str, str], ...] = (),
    multi: dict[str, str] | None = None,
    compose: dict[str, str] | None = None,
) -> Layout:
    multi = multi or {}
    compose = dict(compose or {})
    un = _expand(unshifted, US_UNSHIFTED, multi, code)
    sh = _expand(shifted, US_SHIFTED, multi, code)
    char_to_key: dict[str, tuple[int, bool]] = {}
    for shift, layer in ((False, un), (True, sh)):
        for index, out in enumerate(layer):
            if out in char_to_key:
                raise ValueError(f"layout {code}: output {out!r} appears on two keys")
            char_to_key[out] = (index, shift)
    decompose = {}
    for raw, composed in compose.items():
        if composed in char_to_key or composed in decompose:
            raise ValueError(f"layout {code}: composed {composed!r} is ambiguous")
        if any(ch not in char_to_key for ch in raw):
            raise ValueError(f"layout {code}: dead-key sequence {raw!r} is not typeable")
        decompose[composed] = raw
    return Layout(
        code=code,
        name=name,
        unshifted=un,
        shifted=sh,
        confidence=confidence,
        notes=notes,
        unsure=unsure,
        compose=compose,
        char_to_key=char_to_key,
        decompose=decompose,
        max_output_len=max(len(o) for o in char_to_key),
    )


# --------------------------------------------------------------------------
# English, US QWERTY.  Confidence: sure.
# --------------------------------------------------------------------------
EN = _make(
    "en",
    "English (US QWERTY)",
    ("`1234567890-=", "qwertyuiop[]\\", "asdfghjkl;'", "zxcvbnm,./"),
    ("~!@#$%^&*()_+", "QWERTYUIOP{}|", 'ASDFGHJKL:"', "ZXCVBNM<>?"),
    confidence="sure",
    notes="US ANSI QWERTY. UK and other English layouts move a few symbols and are not covered.",
)

# --------------------------------------------------------------------------
# Russian, ЙЦУКЕН (Windows).  Confidence: sure for letters and for the
# shifted number row; this is the layout printed on essentially every PC
# keyboard sold with Russian legends.
# --------------------------------------------------------------------------
RU = _make(
    "ru",
    "Russian (ЙЦУКЕН, Windows)",
    ("ё1234567890-=", "йцукенгшщзхъ\\", "фывапролджэ", "ячсмитьбю."),
    ("Ё!\"№;%:?*()_+", "ЙЦУКЕНГШЩЗХЪ/", "ФЫВАПРОЛДЖЭ", "ЯЧСМИТЬБЮ,"),
    confidence="sure",
    notes="Standard Windows Russian layout. The 'Russian (Typewriter)' variant is not covered.",
)

# --------------------------------------------------------------------------
# Ukrainian (Windows).  Letters: sure.  The key left of 1 and the letter ґ:
# not sure, see ``unsure``.
# --------------------------------------------------------------------------
UK = _make(
    "uk",
    "Ukrainian (Windows, Enhanced)",
    ("'1234567890-=", "йцукенгшщзхї\\", "фівапролджє", "ячсмитьбю."),
    ("₴!\"№;%:?*()_+", "ЙЦУКЕНГШЩЗХЇ/", "ФІВАПРОЛДЖЄ", "ЯЧСМИТЬБЮ,"),
    confidence="letters sure; two keys unsure",
    notes=(
        "Letter keys follow the Windows 'Ukrainian (Enhanced)' layout. "
        "The letter ґ is typed with AltGr+г or on the extra ISO key, neither of which is modelled, "
        "so ґ/Ґ pass through convert() unchanged."
    ),
    unsure=(
        ("` ~", "Assumed apostrophe (') unshifted and hryvnia sign (₴) shifted, as in the Enhanced layout. "
                "The older 'Ukrainian' layout may produce different characters on this key."),
        ("ґ", "Not on any modelled key (AltGr / ISO key only). Text containing ґ will not round-trip."),
        ("\\ |", "Assumed backslash and slash as in Russian. Some layouts put ґ here."),
    ),
)

# --------------------------------------------------------------------------
# Greek (Windows).  Letters: sure.  Dead keys and Shift+W: fairly sure.
# The ';' key is the tonos dead key: it is pressed BEFORE the vowel, so
# 'kalhm;era' is what you get on a US layout when you meant 'καλημέρα'.
# --------------------------------------------------------------------------
_TONOS = "\u0384"            # ΄  produced by the dead key on its own
_DIALYTIKA = "\u00a8"        # ¨
_DIALYTIKA_TONOS = "\u0385"  # ΅

_GREEK_COMPOSE = {}
for _base, _acc in zip("αεηιουωΑΕΗΙΟΥΩ", "άέήίόύώΆΈΉΊΌΎΏ"):
    _GREEK_COMPOSE[_TONOS + _base] = _acc
for _base, _acc in zip("ιυΙΥ", "ϊϋΪΫ"):
    _GREEK_COMPOSE[_DIALYTIKA + _base] = _acc
for _base, _acc in zip("ιυ", "ΐΰ"):
    _GREEK_COMPOSE[_DIALYTIKA_TONOS + _base] = _acc

EL = _make(
    "el",
    "Greek (Windows)",
    ("`1234567890-=", ";ςερτυθιοπ[]\\", "ασδφγηξκλ" + _TONOS + "'", "ζχψωβνμ,./"),
    ("~!@#$%^&*()_+", ":" + _DIALYTIKA_TONOS + "ΕΡΤΥΘΙΟΠ{}|", "ΑΣΔΦΓΗΞΚΛ" + _DIALYTIKA + '"', "ΖΧΨΩΒΝΜ<>?"),
    confidence="letters sure; dead keys fairly sure",
    notes=(
        "Final sigma (ς) is its own key (W); sigma (σ) is on S. convert() never turns σ into ς or back: "
        "it reproduces exactly what the keys would have typed. "
        "Accented vowels are typed with a dead key first (';' then the vowel) and are composed/decomposed."
    ),
    unsure=(
        ("; :", "Tonos dead key unshifted (sure). Shifted assumed to be the dialytika dead key."),
        ("W", "Shift+W assumed to be the dialytika-tonos dead key (΅). Some layouts may differ."),
        ("standalone dead key", "A dead key not followed by a vowel is represented as the spacing "
                                "characters U+0384 / U+00A8 / U+0385; Windows may emit slightly different ones."),
        ("AltGr", "Euro sign and other AltGr characters are not modelled."),
    ),
    compose=_GREEK_COMPOSE,
)

# --------------------------------------------------------------------------
# Hebrew (Windows 'Hebrew', based on SI-1452).  Letters: sure.
# Punctuation that moves (q w ' / ` and the mirrored brackets): fairly sure.
# Hebrew has no capital letters; Shift+letter gives the Latin capital.
# --------------------------------------------------------------------------
HE = _make(
    "he",
    "Hebrew (Windows, SI-1452)",
    (";1234567890-=", "/'קראטוןםפ][\\", "שדגכעיחלךף,", "זסבהנמצתץ."),
    ("~!@#$%^&*)(_+", "QWERTYUIOP}{|", 'ASDFGHJKL:"', "ZXCVBNM><?"),
    confidence="letters sure; punctuation fairly sure",
    notes=(
        "Shift+letter produces the Latin capital letter (with Caps Lock off). "
        "Niqqud (vowel points), the sheqel sign and other AltGr / Caps Lock+Shift characters are not modelled. "
        "The newer 'Hebrew (Standard)' SI-1452-2 layout moves some punctuation and is not covered."
    ),
    unsure=(
        ("( ) [ ] { } < >", "Assumed mirrored: the key that types '(' on a US layout produces ')' "
                            "and so on for each bracket pair, so that the glyph printed on the key "
                            "matches what is seen in right-to-left text."),
        ("` ~", "Assumed ';' unshifted and '~' shifted."),
        ("q w ' /", "Assumed '/', apostrophe, ',' and '.' respectively (unshifted)."),
    ),
)

# --------------------------------------------------------------------------
# Arabic (101), the standard Windows / PC layout.
# Unshifted layer: sure (this is what is printed on the keys and it is used
# for almost all Arabic typing).  Shifted layer: written from memory and only
# moderately certain; see ``unsure``.
# Four keys produce TWO characters (lam followed by a form of alef).
# --------------------------------------------------------------------------
_FATHA, _FATHATAN, _DAMMA, _DAMMATAN = "\u064e", "\u064b", "\u064f", "\u064c"
_KASRA, _KASRATAN, _SUKUN, _SHADDA, _TATWEEL = "\u0650", "\u064d", "\u0652", "\u0651", "\u0640"

AR = _make(
    "ar",
    "Arabic (101, Windows)",
    ("ذ1234567890-=", "ضصثقفغعهخحجد\\", "شسيبلاتنمكط", "ئءؤر" + _MULTI + "ىةوزظ"),
    (
        _SHADDA + "!@#$%^&*)(_+",
        _FATHA + _FATHATAN + _DAMMA + _DAMMATAN + _MULTI + "إ‘÷×؛<>|",
        _KASRA + _KASRATAN + "][" + _MULTI + "أ" + _TATWEEL + "،/:\"",
        "~" + _SUKUN + "}{" + _MULTI + "آ’,.؟",
    ),
    confidence="unshifted sure; shifted layer moderately sure",
    notes=(
        "Digits are the ASCII digits; whether they display as Arabic-Indic digits is a system setting. "
        "The B key types two characters, lam + alef (لا); Shift+T, Shift+G and Shift+B type lam + إ / أ / آ. "
        "Converting Arabic back to key presses is therefore ambiguous: لا may have been typed as B "
        "or as G then H. convert() always assumes the single key; detect() and fix() try both."
    ),
    unsure=(
        ("Shift+Q W E R A S X `", "Diacritics: fatha, fathatan, damma, dammatan, kasra, kasratan, sukun, shadda. "
                                  "The set is right; the exact key of each is from memory."),
        ("Shift+D F C V", "Assumed ] [ } { in that order."),
        ("Shift+[ ]", "Assumed < and >."),
        ("Shift+U M", "Assumed the curly quotes ‘ and ’."),
        ("Shift+I O", "Assumed ÷ and ×."),
        ("Shift+9 0", "Assumed mirrored: ) then (."),
        ("Shift+Z", "Assumed '~'."),
        ("Shift+L : \"", "Assumed '/', ':' and '\"'."),
        ("Shift+, . ", "Assumed ',' and '.'."),
    ),
    multi={"b": "لا", "T": "لإ", "G": "لأ", "B": "لآ"},
)

LAYOUTS: dict[str, Layout] = {lay.code: lay for lay in (EN, AR, HE, RU, UK, EL)}


def get_layout(code: str) -> Layout:
    """Return the layout for a code such as ``"en"`` or ``"ar"``."""
    try:
        return LAYOUTS[code.lower()]
    except (KeyError, AttributeError):
        known = ", ".join(sorted(LAYOUTS))
        raise ValueError(f"unknown layout {code!r}; known layouts: {known}") from None
