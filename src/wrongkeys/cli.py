"""Command line interface: ``wrongkeys fix|convert|detect|layouts``."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .convert import convert
from .engine import detect, fix
from .layouts import LAYOUTS


def _utf8_streams() -> None:
    """Make stdin/stdout/stderr UTF-8 so non-Latin text survives Windows pipes.

    Standard input is decoded as ``utf-8-sig``, so a leading byte order mark
    (as written by Notepad and PowerShell) is dropped.  Output never gets one.
    """
    for stream, encoding in ((sys.stdin, "utf-8-sig"), (sys.stdout, "utf-8"), (sys.stderr, "utf-8")):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding=encoding, errors="replace")
            except (ValueError, OSError):
                pass


def _read_text(args: argparse.Namespace) -> tuple[str, bool]:
    """Return (text, came_from_stdin)."""
    if args.text:
        return " ".join(args.text), False
    text = sys.stdin.read()
    # Also covers a stream that could not be reconfigured (or was already decoded).
    return text.removeprefix("﻿"), True


def _emit(text: str, from_stdin: bool) -> None:
    sys.stdout.write(text)
    if not from_stdin or not text.endswith("\n"):
        sys.stdout.write("\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wrongkeys",
        description="Detect and repair text typed with the wrong keyboard layout.",
    )
    parser.add_argument("--version", action="version", version=f"wrongkeys {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_fix = sub.add_parser("fix", help="repair mistyped parts of the text (argument or stdin)")
    p_fix.add_argument("text", nargs="*", help="text to repair; read from stdin if omitted")

    p_conv = sub.add_parser("convert", help="remap every key from one layout to another, no guessing")
    p_conv.add_argument("--from", dest="src", required=True, choices=sorted(LAYOUTS), help="layout that was active")
    p_conv.add_argument("--to", dest="dst", required=True, choices=sorted(LAYOUTS), help="layout that was intended")
    p_conv.add_argument("text", nargs="*", help="text to convert; read from stdin if omitted")

    p_det = sub.add_parser("detect", help="say whether the text looks mistyped and what was intended")
    p_det.add_argument("--json", action="store_true", help="print the result as JSON")
    p_det.add_argument("text", nargs="*", help="text to examine; read from stdin if omitted")

    sub.add_parser("layouts", help="list the supported layouts and how sure the tables are")
    return parser


def main(argv: list[str] | None = None) -> int:
    _utf8_streams()
    args = build_parser().parse_args(argv)

    if args.command == "layouts":
        for code in sorted(LAYOUTS):
            layout = LAYOUTS[code]
            print(f"{code}  {layout.name}  [{layout.confidence}]")
            for key, note in layout.unsure:
                print(f"      unsure: {key}: {note}")
        return 0

    text, from_stdin = _read_text(args)
    if args.command == "fix":
        _emit(fix(text), from_stdin)
    elif args.command == "convert":
        _emit(convert(text, args.src, args.dst), from_stdin)
    elif args.command == "detect":
        guess = detect(text.rstrip("\n") if from_stdin else text)
        if args.json:
            print(json.dumps(guess.to_dict(), ensure_ascii=False))
        elif guess.mistyped:
            print(f"mistyped: typed on {guess.typed_layout}, meant {guess.language} "
                  f"(confidence {guess.confidence:.2f}, runner-up {guess.runner_up})")
            print(guess.repaired)
        else:
            language = guess.language or "unknown"
            print(f"not mistyped: looks like {language} "
                  f"(confidence {guess.confidence:.2f}, runner-up {guess.runner_up})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
