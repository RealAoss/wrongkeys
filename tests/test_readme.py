"""Execute every example in README.md.

* ``python`` code blocks that contain ``>>>`` are run as doctests.
* ``console`` code blocks are replayed: each ``$ wrongkeys ...`` line is run
  through the CLI and its output compared with the lines that follow.  A line
  of the form ``$ echo "text" | wrongkeys ...`` feeds ``text`` to stdin.  An
  output line consisting of ``...`` means "more output follows, not shown".
"""

# Make the tests runnable from a fresh checkout without installing the package.
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import contextlib
import doctest
import io
import os
import re
import shlex
import unittest
from unittest import mock

from wrongkeys.cli import main

README = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "README.md")
BLOCK_RE = re.compile(r"^```(\w*)\n(.*?)^```", re.DOTALL | re.MULTILINE)
ECHO_RE = re.compile(r'^echo "(.*)" \| (wrongkeys .*)$')


def _blocks(kind):
    with open(README, encoding="utf-8") as handle:
        text = handle.read()
    return [body for lang, body in BLOCK_RE.findall(text) if lang == kind]


def _console_examples():
    """Yield (command line, stdin or None, expected output lines)."""
    for block in _blocks("console"):
        current = None
        for line in block.splitlines():
            if line.startswith("$ "):
                if current:
                    yield current
                current = (line[2:], [])
            elif current is not None:
                current[1].append(line)
        if current:
            yield current


class ReadmeTests(unittest.TestCase):
    def test_python_examples(self):
        blocks = [b for b in _blocks("python") if ">>>" in b]
        self.assertGreaterEqual(len(blocks), 3, "README should contain doctest-style examples")
        parser = doctest.DocTestParser()
        runner = doctest.DocTestRunner(optionflags=doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE)
        attempted = 0
        for index, block in enumerate(blocks):
            test = parser.get_doctest(block, {}, f"README block {index}", README, 0)
            report = io.StringIO()
            result = runner.run(test, out=report.write, clear_globs=True)
            attempted += result.attempted
            self.assertEqual(result.failed, 0, report.getvalue())
        self.assertGreaterEqual(attempted, 10)

    def test_console_examples(self):
        examples = list(_console_examples())
        self.assertGreaterEqual(len(examples), 6, "README should contain console examples")
        for command, expected in examples:
            with self.subTest(command=command):
                stdin = None
                match = ECHO_RE.match(command)
                if match:
                    stdin, command = match.group(1) + "\n", match.group(2)
                argv = shlex.split(command)
                self.assertEqual(argv[0], "wrongkeys")
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    if stdin is None:
                        code = main(argv[1:])
                    else:
                        with mock.patch("sys.stdin", io.StringIO(stdin)):
                            code = main(argv[1:])
                self.assertEqual(code, 0)
                actual = out.getvalue().splitlines()
                while expected and not expected[-1].strip():
                    expected = expected[:-1]
                if expected and expected[-1].strip() == "...":
                    expected = expected[:-1]
                    actual = actual[:len(expected)]
                self.assertEqual(actual, expected)

    def test_readme_makes_no_pypi_claim_and_has_install_line(self):
        with open(README, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("pip install git+https://github.com/RealAoss/wrongkeys", text)
        self.assertNotIn("pip install wrongkeys", text)


if __name__ == "__main__":
    unittest.main()
