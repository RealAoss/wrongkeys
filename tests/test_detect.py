# Make the tests runnable from a fresh checkout without installing the package.
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import unittest

from wrongkeys import Guess, conversions, convert, detect, fix, is_protected
from wrongkeys.data import ar, el, en, he, ru, uk
from wrongkeys.models import analyze

# (typed text, layout that was active, intended language, intended text)
CLEAR_CASES = [
    ("hgsghl ugd;l", "en", "ar", "السلام عليكم"),
    ("akuo guko", "en", "he", "שלום עולם"),
    ("ghbdtn? rfr ltkf&", "en", "ru", "привет, как дела?"),
    ("lzre. pf ljgjvjue", "en", "uk", "дякую за допомогу"),
    ("kalhm;era ti k;aneiw", "en", "el", "καλημέρα τι κάνεις"),
    ("руддщ цщкдв", "ru", "en", "hello world"),
    ("اثممخ صخقمي", "ar", "en", "hello world"),
    ("יקךךם 'םרךג", "he", "en", "hello world"),
    ("ηελλο ςορλδ", "el", "en", "hello world"),
    ("Ghbdtn", "en", "ru", "Привет"),
]

LEAVE_ALONE = [
    "hello world",
    "The meeting is at three o'clock tomorrow.",
    "السلام عليكم ورحمة الله",
    "שלום, מה שלומך היום?",
    "Привет, как у тебя дела?",
    "Привіт, як у тебе справи?",
    "Καλημέρα, τι κάνεις σήμερα;",
    "ok", "id", "no", "thx", "lol", "btw", "k", "x",
    "12345", "3.14", "12:30", "2026-11-24",
    "https://example.com/path?q=1",
    "user@example.com",
    "@someone", "#topic",
    "for i in range(10): print(i)",
    "git commit -m 'fix typo'",
    "pip install requests",
    "x = y + 1",
    "main.py", "README.md",
    "run `git status` first",
    "I learned the word привет today",
    "как сказать hello по-русски",
    "my name in Arabic is محمد",
    "wifi не работает",
    "bonjour tout le monde",
    "Nguyen", "Krzysztof", "kubernetes", "nginx",
    "", " ", "\n", "...", "?!", "😀",
]


class ClearCaseTests(unittest.TestCase):
    def test_detect_clear_cases(self):
        for typed, layout, lang, intended in CLEAR_CASES:
            with self.subTest(text=typed):
                guess = detect(typed)
                self.assertIsInstance(guess, Guess)
                self.assertTrue(guess.mistyped)
                self.assertEqual(guess.typed_layout, layout)
                self.assertEqual(guess.language, lang)
                self.assertEqual(guess.repaired, intended)
                self.assertGreater(guess.confidence, 0.5)
                self.assertLessEqual(guess.confidence, 1.0)
                self.assertIsNotNone(guess.runner_up)

    def test_clear_cases_agree_with_convert(self):
        for typed, layout, lang, intended in CLEAR_CASES:
            with self.subTest(text=typed):
                # conversions() because Arabic lam-alef may be one key (b) or two (g, h).
                self.assertIn(typed, conversions(intended, lang, layout))

    def test_fix_clear_cases(self):
        for typed, _, _, intended in CLEAR_CASES:
            with self.subTest(text=typed):
                self.assertEqual(fix(typed), intended)

    def test_lam_alef_ambiguity_is_resolved_with_the_english_model(self):
        typed = convert("turn right at the light", "en", "ar")
        self.assertEqual(convert(typed, "ar", "en"), "turn ribt at the libt")
        self.assertEqual(fix(typed), "turn right at the light")
        self.assertEqual(detect(typed).repaired, "turn right at the light")

    def test_to_dict(self):
        data = detect("ghbdtn vbh").to_dict()
        self.assertEqual(
            sorted(data), ["confidence", "language", "mistyped", "repaired", "runner_up", "typed_layout"]
        )
        self.assertEqual(data["repaired"], "привет мир")


class LeaveAloneTests(unittest.TestCase):
    def test_fix_leaves_correct_text_alone(self):
        for text in LEAVE_ALONE:
            with self.subTest(text=text):
                self.assertEqual(fix(text), text)

    def test_detect_leaves_correct_text_alone(self):
        for text in LEAVE_ALONE:
            with self.subTest(text=text):
                guess = detect(text)
                self.assertFalse(guess.mistyped)
                self.assertEqual(guess.repaired, text)
                self.assertIsNone(guess.typed_layout)
                self.assertGreaterEqual(guess.confidence, 0.0)
                self.assertLessEqual(guess.confidence, 1.0)

    def test_language_of_correct_text(self):
        cases = {
            "hello world": "en",
            "السلام عليكم": "ar",
            "שלום עולם": "he",
            "Привет, как дела": "ru",
            "Дякую за допомогу": "uk",
            "Καλημέρα σας": "el",
            "12345": None,
        }
        for text, lang in cases.items():
            with self.subTest(text=text):
                self.assertEqual(detect(text).language, lang)

    def test_sample_sentences_are_not_changed(self):
        for module in (en, ar, he, ru, uk, el):
            for line in module.SENTENCES.strip().splitlines():
                with self.subTest(sentence=line):
                    self.assertEqual(fix(line), line)
                    self.assertFalse(detect(line).mistyped)

    def test_short_input_is_left_alone_even_if_it_could_be_a_word(self):
        # "id" is what you get when typing the Arabic word for "she" on a US layout,
        # and "yt" is Russian "не".  Two letters are not enough evidence.
        for text in ("id", "yt", "b", "z", "rfr"):
            with self.subTest(text=text):
                self.assertEqual(fix(text), text)
                self.assertFalse(detect(text).mistyped)

    def test_partly_mistyped_text_is_not_flagged_as_a_whole(self):
        guess = detect("I said ghbdtn vbh to him")
        self.assertFalse(guess.mistyped)
        self.assertEqual(guess.repaired, "I said ghbdtn vbh to him")
        self.assertEqual(guess.runner_up, "en->ru")


class FixTests(unittest.TestCase):
    def test_half_right_sentence(self):
        self.assertEqual(fix("I said ghbdtn vbh to him"), "I said привет мир to him")
        self.assertEqual(fix("она сказала руддщ цщкдв и ушла"), "она сказала hello world и ушла")

    def test_protected_tokens_inside_a_mistyped_sentence(self):
        self.assertEqual(
            fix("yfgbib vyt yf user@example.com gj;fkeqcnf"),
            "напиши мне на user@example.com пожалуйста",
        )
        self.assertEqual(
            fix("cvjnhb https://example.com/page xnj 'nj nfrjt"),
            "смотри https://example.com/page что это такое",
        )
        self.assertEqual(fix("dcnhtxf d 10:30 pfdnhf enhjv"), "встреча в 10:30 завтра утром")

    def test_code_span_is_kept(self):
        self.assertEqual(fix("pfgecnb `git status` gj;fkeqcnf"), "запусти `git status` пожалуйста")
        self.assertEqual(fix("the `ghbdtn` variable"), "the `ghbdtn` variable")

    def test_fenced_code_block_is_kept(self):
        text = "ghbdtn vbh\n```\nghbdtn vbh\n```\nghbdtn vbh"
        self.assertEqual(fix(text), "привет мир\n```\nghbdtn vbh\n```\nпривет мир")

    def test_lines_are_handled_separately(self):
        self.assertEqual(fix("line one\nghbdtn vbh\nline three"), "line one\nпривет мир\nline three")

    def test_whitespace_is_preserved(self):
        self.assertEqual(fix("  ghbdtn   vbh \t"), "  привет   мир \t")

    def test_emoji_and_other_scripts_pass_through(self):
        self.assertEqual(fix("ghbdtn 😀 vbh"), "привет 😀 мир")

    def test_fix_is_idempotent_on_examples(self):
        for typed, _, _, _ in CLEAR_CASES:
            with self.subTest(text=typed):
                once = fix(typed)
                self.assertEqual(fix(once), once)


class ProtectedTokenTests(unittest.TestCase):
    def test_protected(self):
        for token in ("https://example.com", "www.example.org", "example.com", "user@example.com",
                      "@handle", "#tag", "12345", "3.14", "v2", "mp3", "main.py", "foo_bar", "f(x)",
                      "a=b", "--help", "C:\\dir", "std::cout", "/usr/local/bin"):
            with self.subTest(token=token):
                self.assertTrue(is_protected(token))

    def test_not_protected(self):
        for token in ("hello", "ghbdtn", "ugd;l", "k.lb", "[]d]", "привет", "user@пример"):
            with self.subTest(token=token):
                self.assertFalse(is_protected(token))


class InternationalDomainTests(unittest.TestCase):
    """0.1.1: URLs and domains in any script are protected (they used to be remapped)."""

    IDN_TOKENS = (
        "яндекс.рф", "пример.рф/путь", "яндекс.рф.", "(яндекс.рф)", "https://пример.рф", "http://bücher.de/x",
        "www.пример.рф", "www.bücher.de", "приклад.укр", "пример.срб", "пример.москва", "bücher.de",
        "παράδειγμα.ελ", "דוגמה.ישראל", "مثال.السعودية", "موقع.امارات", "مثال.مصر", "иван@почта.рф",
        "почта.ru",
    )

    def test_idn_tokens_are_protected(self):
        for token in self.IDN_TOKENS:
            with self.subTest(token=token):
                self.assertTrue(is_protected(token))

    def test_reported_case(self):
        self.assertEqual(fix("руддщ цщкдв яндекс.рф"), "hello world яндекс.рф")

    def test_idn_domains_survive_inside_a_mistyped_sentence(self):
        for token in ("яндекс.рф", "пример.рф/путь", "https://пример.рф", "www.пример.рф", "приклад.укр",
                      "παράδειγμα.ελ", "דוגמה.ישראל", "مثال.السعودية", "موقع.امارات", "مثال.مصر"):
            with self.subTest(token=token):
                self.assertEqual(fix("руддщ цщкдв " + token), "hello world " + token)

    def test_text_with_a_period_is_not_protected(self):
        # Not domains: no known TLD after the last period, or a file extension
        # (extensions count only for ASCII tokens).
        for token in ("руддщ.цщкдв", "фтв.щк", "привет.", "т.е.", "ε.γ.", "שלום.עולם", "user@пример",
                      "пример.py", "пример.txt", "привет.мир", "ццц"):
            with self.subTest(token=token):
                self.assertFalse(is_protected(token))

    def test_mistyped_russian_with_period_and_comma_keys_is_still_repaired(self):
        # On the Russian layout "ю" is the "." key and "б" is the "," key.
        self.assertEqual(fix(",f,eirf"), "бабушка")
        self.assertEqual(fix("z k.,k. nt,z"), "я люблю тебя")
        # A trailing "." is ambiguous (full stop or "ю"); only require that the word is repaired.
        self.assertTrue(fix("ghbdtn. rfr ltkf").startswith("привет"))
        self.assertTrue(fix("ghbdtn. rfr ltkf").endswith(" как дела"))
        self.assertTrue(fix("ghbdtn.").startswith("привет"))

    def test_mistyped_english_with_slash_key_is_still_repaired(self):
        # On the Russian layout "." is the "/" key.
        self.assertEqual(fix("руддщ.цщкдв"), "hello/world")
        self.assertEqual(fix("руддщ цщкдв фтв.щк"), "hello world and/or")


class Regressions013Tests(unittest.TestCase):
    def test_address_in_angle_brackets_is_kept(self):
        self.assertTrue(is_protected("<ceo@abc.de>"))
        self.assertEqual(fix("yfgbib vyt yf <ceo@abc.de> gj;fkeqcnf"),
                         "\u043d\u0430\u043f\u0438\u0448\u0438 \u043c\u043d\u0435 \u043d\u0430 <ceo@abc.de> "
                         "\u043f\u043e\u0436\u0430\u043b\u0443\u0439\u0441\u0442\u0430")

    def test_line_with_a_closed_triple_backtick_span_is_repaired(self):
        self.assertEqual(fix("pfgecnb ```git status``` gj;fkeqcnf"),
                         "\u0437\u0430\u043f\u0443\u0441\u0442\u0438 ```git status``` "
                         "\u043f\u043e\u0436\u0430\u043b\u0443\u0439\u0441\u0442\u0430")
        self.assertEqual(fix("```\nghbdtn\n```"), "```\nghbdtn\n```")

    def test_time_and_decimal_inside_a_mistyped_run(self):
        for lang in ("ru", "he", "ar"):
            with self.subTest(lang=lang):
                self.assertEqual(fix(convert("Meeting at 10:30 in room 5", "en", lang)), "Meeting at 10:30 in room 5")
                self.assertEqual(fix(convert("The price is 12.50 dollars", "en", lang)), "The price is 12.50 dollars")
        # alone, or among text that is meant in Russian, it is left as typed
        self.assertEqual(fix("10\u041630"), "10\u041630")
        self.assertEqual(fix("ghbdtn 10\u041630"), "\u043f\u0440\u0438\u0432\u0435\u0442 10\u041630")


class ModelTests(unittest.TestCase):
    def test_real_words_score_higher_than_remapped_noise(self):
        pairs = [("en", "keyboard", "ru", "лунищфкв"), ("ru", "клавиатура", "en", "rkfdbfnehf"),
                 ("ar", "مدرسة", "en", "l]vsm"), ("he", "מחשב", "en", "njac"), ("el", "ψωμί", "en", "cvm;i"),
                 ("uk", "дякую", "en", "lzre.")]
        for lang, word, other, noise in pairs:
            with self.subTest(word=word):
                self.assertGreater(analyze(lang, word).score, 0)
                self.assertLess(analyze(other, noise).score, 0)

    def test_word_lists_have_a_few_hundred_words(self):
        from wrongkeys.models import get_language
        for code in ("en", "ar", "he", "ru", "uk", "el"):
            with self.subTest(lang=code):
                self.assertGreater(len(get_language(code).words), 300)


if __name__ == "__main__":
    unittest.main()
