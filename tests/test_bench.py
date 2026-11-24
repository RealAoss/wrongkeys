"""Sanity checks for the development set and the benchmark runner."""

# Make the tests runnable from a fresh checkout without installing the package.
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import contextlib
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCH = os.path.join(ROOT, "bench")
if BENCH not in sys.path:
    sys.path.insert(0, BENCH)

import dataset  # noqa: E402
import run as bench_run  # noqa: E402

from wrongkeys import LAYOUTS, convert  # noqa: E402


class DatasetTests(unittest.TestCase):
    def test_two_hundred_phrases_per_language(self):
        for lang in dataset.LANGS:
            with self.subTest(lang=lang):
                items = dataset.phrases(lang)
                self.assertEqual(len(items), 200)
                self.assertEqual(len(set(items)), len(items), "duplicate phrases")
                buckets = {dataset.bucket(p) for p in items}
                self.assertEqual(buckets, {"1 word", "2-3 words", "4+ words"})

    def test_phrases_are_typeable_and_round_trip(self):
        for lang in dataset.OTHER:
            layout = LAYOUTS[lang]
            for phrase in dataset.phrases(lang):
                with self.subTest(lang=lang, phrase=phrase):
                    self.assertTrue(all(ch == " " or layout.typeable(ch) for ch in phrase))
                    self.assertEqual(convert(convert(phrase, lang, "en"), "en", lang), phrase)

    def test_mistyped_items(self):
        items = dataset.mistyped_items()
        self.assertGreater(len(items), 1500)
        for item in items[::37]:
            with self.subTest(text=item["text"]):
                self.assertNotEqual(item["text"], item["expected"])
                self.assertIn(item["lang"], dataset.LANGS)
                self.assertIn(item["bucket"], bench_run.BUCKETS)

    def test_correct_items_cover_the_hard_categories(self):
        categories = {item["category"] for item in dataset.correct_items()}
        for wanted in ("code", "url_email_handle", "number", "short_token", "mixed", "correct en", "correct ar"):
            self.assertIn(wanted, categories)

    def test_no_personal_data(self):
        with open(os.path.join(BENCH, "dataset.py"), encoding="utf-8") as handle:
            text = handle.read()
        import re
        emails = set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text))
        self.assertLessEqual(emails, {"user@example.com"})


class RunnerTests(unittest.TestCase):
    def test_baseline(self):
        self.assertEqual(bench_run.baseline_fix("hello world"), "hello world")
        self.assertEqual(bench_run.baseline_fix("ghbdtn"), "привет")
        self.assertEqual(bench_run.baseline_fix("12345"), "12345")
        self.assertTrue(bench_run.baseline_detect("руддщ"))

    def test_blind_set_is_optional(self):
        if os.path.exists(os.path.join(BENCH, "blind.py")):
            self.skipTest("a blind set is present")
        self.assertIsNone(bench_run._load_blind())

    def test_report_runs_on_a_small_sample(self):
        mistyped = dataset.mistyped_items()[::200]
        correct = dataset.correct_items()[::200]
        from wrongkeys import detect, fix
        result = bench_run._evaluate(mistyped, correct, lambda t: detect(t).mistyped, fix)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            bench_run._report("sample", result, show_errors=5)
        self.assertIn("wrongly changed", out.getvalue())
        self.assertIn("1 word", out.getvalue())


if __name__ == "__main__":
    unittest.main()
