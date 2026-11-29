# Make the tests runnable from a fresh checkout without installing the package.
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import contextlib
import io
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

from wrongkeys import __version__
from wrongkeys.cli import main

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(args, stdin=None):
    """Run the CLI in-process; return (exit code, stdout)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        if stdin is None:
            code = main(args)
        else:
            with mock.patch("sys.stdin", io.StringIO(stdin)):
                code = main(args)
    return code, out.getvalue()


class CliTests(unittest.TestCase):
    def test_fix_argument(self):
        self.assertEqual(run(["fix", "hgsghl ugd;l"]), (0, "السلام عليكم\n"))

    def test_fix_several_arguments_are_joined(self):
        self.assertEqual(run(["fix", "ghbdtn", "vbh"]), (0, "привет мир\n"))

    def test_fix_stdin_keeps_lines(self):
        code, out = run(["fix"], stdin="ghbdtn vbh\nhello world\n")
        self.assertEqual(code, 0)
        self.assertEqual(out, "привет мир\nhello world\n")

    def test_fix_stdin_without_trailing_newline(self):
        self.assertEqual(run(["fix"], stdin="akuo guko"), (0, "שלום עולם\n"))

    def test_fix_stdin_with_byte_order_mark(self):
        # 0.1.1: a BOM that reached the text (stream not reconfigurable) is dropped too.
        self.assertEqual(run(["fix"], stdin="﻿ghbdtn vbh\n"), (0, "привет мир\n"))

    def test_detect_stdin_with_byte_order_mark(self):
        code, out = run(["detect", "--json"], stdin="﻿ghbdtn vbh\n")
        data = json.loads(out)
        self.assertTrue(data["mistyped"])
        self.assertEqual(data["repaired"], "привет мир")

    def test_convert(self):
        self.assertEqual(run(["convert", "--from", "en", "--to", "ar", "hgsghl ugd;l"]), (0, "السلام عليكم\n"))
        self.assertEqual(run(["convert", "--from", "ru", "--to", "en", "привет"]), (0, "ghbdtn\n"))

    def test_convert_stdin(self):
        self.assertEqual(run(["convert", "--from", "en", "--to", "el"], stdin="kalhm;era\n"), (0, "καλημέρα\n"))

    def test_convert_rejects_unknown_layout(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            run(["convert", "--from", "en", "--to", "xx", "abc"])

    def test_detect_text_output(self):
        code, out = run(["detect", "ghbdtn vbh"])
        self.assertEqual(code, 0)
        lines = out.splitlines()
        self.assertTrue(lines[0].startswith("mistyped: typed on en, meant ru"))
        self.assertEqual(lines[1], "привет мир")

    def test_detect_not_mistyped(self):
        code, out = run(["detect", "hello world"])
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("not mistyped: looks like en"))

    def test_detect_json(self):
        code, out = run(["detect", "--json", "hgsghl ugd;l"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertTrue(data["mistyped"])
        self.assertEqual(data["language"], "ar")
        self.assertEqual(data["typed_layout"], "en")
        self.assertEqual(data["repaired"], "السلام عليكم")
        self.assertIn("السلام", out)  # not \\u-escaped

    def test_detect_json_stdin(self):
        code, out = run(["detect", "--json"], stdin="hello world\n")
        data = json.loads(out)
        self.assertFalse(data["mistyped"])
        self.assertEqual(data["repaired"], "hello world")

    def test_layouts(self):
        code, out = run(["layouts"])
        self.assertEqual(code, 0)
        for code_name in ("en", "ar", "he", "ru", "uk", "el"):
            self.assertRegex(out, rf"(?m)^{code_name}  ")
        self.assertIn("unsure:", out)

    def test_version(self):
        out = io.StringIO()
        with self.assertRaises(SystemExit) as caught, contextlib.redirect_stdout(out):
            main(["--version"])
        self.assertEqual(caught.exception.code, 0)
        self.assertIn(__version__, out.getvalue())

    def test_no_command_is_an_error(self):
        with self.assertRaises(SystemExit) as caught, contextlib.redirect_stderr(io.StringIO()):
            main([])
        self.assertNotEqual(caught.exception.code, 0)


class SubprocessTests(unittest.TestCase):
    """Run ``python -m wrongkeys`` through real pipes: output must be UTF-8 on every platform."""

    def _run(self, args, data=None):
        env = dict(os.environ)
        env["PYTHONPATH"] = os.path.join(ROOT, "src") + os.pathsep + env.get("PYTHONPATH", "")
        env.pop("PYTHONIOENCODING", None)  # the CLI must not depend on it
        env.pop("PYTHONUTF8", None)
        return subprocess.run(
            [sys.executable, "-m", "wrongkeys", *args], input=data, capture_output=True, env=env, timeout=120
        )

    def test_utf8_output_through_a_pipe(self):
        result = self._run(["fix", "hgsghl ugd;l"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.decode("utf-8").strip(), "السلام عليكم")

    def test_utf8_input_through_a_pipe(self):
        result = self._run(["fix"], data="руддщ цщкдв\n".encode("utf-8"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.decode("utf-8").strip(), "hello world")

    def test_utf8_bom_on_stdin_is_removed(self):
        # 0.1.1: bytes EF BB BF before the text used to block the repair.
        result = self._run(["fix"], data=b"\xef\xbb\xbf" + b"ghbdtn vbh\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(result.stdout.startswith(b"\xef\xbb\xbf"), result.stdout)
        self.assertEqual(result.stdout.decode("utf-8").strip(), "привет мир")

    def test_utf8_bom_on_stdin_with_correct_text(self):
        result = self._run(["fix"], data=b"\xef\xbb\xbfhello world\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.decode("utf-8").strip(), "hello world")
        self.assertNotIn("﻿", result.stdout.decode("utf-8"))

    def test_utf8_bom_from_a_file_on_stdin(self):
        # A file saved "UTF-8 with BOM" (Notepad, PowerShell) redirected into the CLI.
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "input.txt")
            with open(path, "w", encoding="utf-8-sig") as handle:
                handle.write("руддщ цщкдв\n")
            with open(path, "rb") as handle:
                result = self._run(["fix"], data=handle.read())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.decode("utf-8").strip(), "hello world")

    def test_non_ascii_argument(self):
        result = self._run(["convert", "--from", "ru", "--to", "en", "привет"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.decode("utf-8").strip(), "ghbdtn")


if __name__ == "__main__":
    unittest.main()
