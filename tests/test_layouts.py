# Make the tests runnable from a fresh checkout without installing the package.
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import itertools
import string
import unittest

from wrongkeys import LAYOUTS, conversions, convert, get_layout
from wrongkeys.layouts import KEY_COUNT, US_SHIFTED, US_UNSHIFTED

CODES = sorted(LAYOUTS)
TONOS = chr(0x0384)  # what the Greek tonos dead key leaves when no vowel follows


class LayoutTableTests(unittest.TestCase):
    def test_six_layouts(self):
        self.assertEqual(CODES, ["ar", "el", "en", "he", "ru", "uk"])

    def test_every_layout_has_all_keys(self):
        for code, layout in LAYOUTS.items():
            with self.subTest(layout=code):
                self.assertEqual(len(layout.unshifted), KEY_COUNT)
                self.assertEqual(len(layout.shifted), KEY_COUNT)
                self.assertTrue(all(layout.unshifted))
                self.assertTrue(all(layout.shifted))

    def test_no_output_on_two_keys(self):
        for code, layout in LAYOUTS.items():
            with self.subTest(layout=code):
                outputs = list(layout.unshifted) + list(layout.shifted)
                self.assertEqual(len(outputs), len(set(outputs)))

    def test_us_layout_is_ascii_printable(self):
        self.assertEqual(sorted(US_UNSHIFTED + US_SHIFTED), sorted(string.printable.strip()))

    def test_known_keys(self):
        cases = [
            ("ru", "q", "й"), ("ru", "`", "ё"), ("ru", "/", "."), ("ru", "?", ","), ("ru", "#", "№"),
            ("uk", "s", "і"), ("uk", "]", "ї"), ("uk", "'", "є"), ("uk", "`", "'"),
            ("el", "q", ";"), ("el", "w", "ς"), ("el", "s", "σ"), ("el", "v", "ω"), ("el", "Q", ":"),
            ("he", "a", "ש"), ("he", "q", "/"), ("he", "w", "'"), ("he", ",", "ת"), ("he", "/", "."),
            ("he", ";", "ף"), ("he", "A", "A"), ("he", "(", ")"), ("he", "[", "]"),
            ("ar", "a", "ش"), ("ar", "`", "ذ"), ("ar", ";", "ك"), ("ar", "/", "ظ"), ("ar", "H", "أ"),
            ("ar", "?", "؟"), ("ar", "K", "،"),
        ]
        for code, key, expected in cases:
            with self.subTest(layout=code, key=key):
                self.assertEqual(convert(key, "en", code), expected)

    def test_unsure_keys_are_documented(self):
        for code in ("ar", "he", "uk", "el"):
            with self.subTest(layout=code):
                self.assertTrue(LAYOUTS[code].unsure)
        self.assertEqual(LAYOUTS["en"].confidence, "sure")
        self.assertEqual(LAYOUTS["ru"].confidence, "sure")

    def test_unknown_layout(self):
        with self.assertRaises(ValueError):
            get_layout("xx")
        with self.assertRaises(ValueError):
            convert("abc", "en", "klingon")


class RoundTripTests(unittest.TestCase):
    def test_every_key_round_trips_for_every_pair(self):
        for src, dst in itertools.permutations(CODES, 2):
            layout = LAYOUTS[src]
            for output in layout.unshifted + layout.shifted:
                with self.subTest(src=src, dst=dst, output=output):
                    there = convert(output, src, dst)
                    self.assertEqual(convert(there, dst, src), output)

    def test_a_key_maps_to_the_same_key(self):
        for src, dst in itertools.permutations(CODES, 2):
            a, b = LAYOUTS[src], LAYOUTS[dst]
            for index in range(KEY_COUNT):
                with self.subTest(src=src, dst=dst, key=index):
                    self.assertEqual(convert(a.unshifted[index], src, dst), b.unshifted[index])
                    self.assertEqual(convert(a.shifted[index], src, dst), b.shifted[index])

    def test_ascii_text_round_trips_through_each_layout(self):
        # No "gh" here: on the Arabic layout that sequence reads back as the B key (tested below).
        text = "The quick brown fox jumps over the lazy dog, 1234567890 times! (Really?) [yes] {no} <ok> a;b:c 'q' \"w\""
        for code in CODES:
            if code == "en":
                continue
            with self.subTest(layout=code):
                self.assertEqual(convert(convert(text, "en", code), code, "en"), text)

    def test_native_text_round_trips_through_english(self):
        samples = {
            "ar": "السلام عليكم، كيف حالك؟ لا بأس. أهلا وسهلا!",
            "he": "שלום, מה שלומך? הכל בסדר.",
            "ru": "Привет, как дела? Всё хорошо. Съешь ещё этих булочек!",
            "uk": "Привіт, як справи? Все добре. П'ять їжаків.",
            "el": "Καλημέρα, τι κάνεις; Όλα καλά. Ο Σίσυφος μιλάει ρωμαίικα, προϋπόθεση, ταΐζω.",
        }
        for code, text in samples.items():
            with self.subTest(layout=code):
                typed = convert(text, code, "en")
                self.assertTrue(typed.isascii(), typed)
                self.assertEqual(convert(typed, "en", code), text)

    def test_same_layout_is_identity(self):
        self.assertEqual(convert("anything ✓", "ru", "ru"), "anything ✓")


class MultiCharacterKeyTests(unittest.TestCase):
    def test_lam_alef_keys(self):
        self.assertEqual(convert("b", "en", "ar"), "لا")
        self.assertEqual(convert("T", "en", "ar"), "لإ")
        self.assertEqual(convert("G", "en", "ar"), "لأ")
        self.assertEqual(convert("B", "en", "ar"), "لآ")

    def test_lam_alef_back_to_one_key(self):
        self.assertEqual(convert("لا", "ar", "en"), "b")
        self.assertEqual(convert("سلام", "ar", "en"), "sbl")
        self.assertEqual(convert("لأن", "ar", "en"), "Gk")

    def test_lam_then_other_letter_is_two_keys(self):
        self.assertEqual(convert("لي", "ar", "en"), "gd")

    def test_ambiguity_is_exposed(self):
        # "high" typed on the Arabic layout ends in lam + alef, which looks like the B key.
        typed = convert("high", "en", "ar")
        self.assertEqual(typed, "اهلا")
        self.assertEqual(convert(typed, "ar", "en"), "hib")
        self.assertEqual(conversions(typed, "ar", "en"), ["hib", "high"])

    def test_conversions_without_ambiguity(self):
        self.assertEqual(conversions("ghbdtn", "en", "ru"), ["привет"])
        self.assertEqual(conversions("x", "en", "en"), ["x"])

    def test_conversions_limit(self):
        text = "لا" * 6
        self.assertLessEqual(len(conversions(text, "ar", "en", limit=8)), 8)
        self.assertEqual(conversions(text, "ar", "en")[0], "b" * 6)


class ShiftAndCaseTests(unittest.TestCase):
    def test_case_is_kept_where_the_target_has_case(self):
        self.assertEqual(convert("Ghbdtn", "en", "ru"), "Привет")
        self.assertEqual(convert("GHBDTN", "en", "ru"), "ПРИВЕТ")
        self.assertEqual(convert("Привет", "ru", "en"), "Ghbdtn")
        self.assertEqual(convert("Ελλάδα", "el", "en"), "Ell;ada")

    def test_shifted_punctuation(self):
        self.assertEqual(convert("ghbdtn? rfr ltkf&", "en", "ru"), "привет, как дела?")
        self.assertEqual(convert("привет, как дела?", "ru", "en"), "ghbdtn? rfr ltkf&")

    def test_hebrew_shift_gives_latin_capitals(self):
        self.assertEqual(convert("Hello", "en", "he"), "Hקךךם")
        self.assertEqual(convert("Hקךךם", "he", "en"), "Hello")

    def test_arabic_shift_layer(self):
        self.assertEqual(convert("Hello", "en", "ar"), "أثممخ")
        self.assertEqual(convert("أثممخ", "ar", "en"), "Hello")

    def test_greek_dead_keys(self):
        self.assertEqual(convert("kalhm;era", "en", "el"), "καλημέρα")
        self.assertEqual(convert("καλημέρα", "el", "en"), "kalhm;era")
        self.assertEqual(convert(":i", "en", "el"), "ϊ")
        self.assertEqual(convert("Wi", "en", "el"), "ΐ")
        self.assertEqual(convert("ΰ", "el", "en"), "Wy")
        self.assertEqual(convert(";A", "en", "el"), "Ά")

    def test_greek_dead_key_without_vowel(self):
        self.assertEqual(convert("a; b", "en", "el"), "α" + TONOS + " β")
        self.assertEqual(convert("α" + TONOS + " β", "el", "en"), "a; b")
        self.assertEqual(convert(";k", "en", "el"), TONOS + "κ")

    def test_greek_final_sigma_is_its_own_key(self):
        self.assertEqual(convert("was", "en", "el"), "ςασ")
        self.assertEqual(convert("λόγος", "el", "en"), "l;ogow")


class PassThroughTests(unittest.TestCase):
    def test_unknown_characters_pass_through(self):
        self.assertEqual(convert("ghbdtn 😀\tvbh\n", "en", "ru"), "привет 😀\tмир\n")
        self.assertEqual(convert("日本語", "en", "ru"), "日本語")

    def test_other_script_passes_through(self):
        self.assertEqual(convert("привет hello", "en", "ar"), "привет اثممخ")

    def test_ukrainian_ghe_with_upturn_is_not_modelled(self):
        self.assertEqual(convert("ґ", "uk", "en"), "ґ")

    def test_empty(self):
        self.assertEqual(convert("", "en", "ru"), "")


if __name__ == "__main__":
    unittest.main()
