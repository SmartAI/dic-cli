"""dic — look up a word from an MDX dictionary in the terminal."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from rich.console import Console

from .mdx import DictionaryError, MdxDictionary
from .parse import parse_entries
from .render import render_entries

DEFAULT_MDX = Path.home() / "Library/Eudb_en/longman6.mdx"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="dic", description="Look up a word in an MDX dictionary."
    )
    parser.add_argument("word")
    parser.add_argument("--html", action="store_true", help="dump raw entry HTML")
    parser.add_argument(
        "--dict",
        dest="dict_path",
        metavar="PATH",
        help=f"MDX file (default: $DIC_MDX_PATH or {DEFAULT_MDX})",
    )
    args = parser.parse_args(argv)

    path = Path(args.dict_path or os.environ.get("DIC_MDX_PATH") or DEFAULT_MDX)
    try:
        dictionary = MdxDictionary(path)
    except DictionaryError as exc:
        print(f"dic: {exc}", file=sys.stderr)
        print("point --dict PATH or DIC_MDX_PATH at an .mdx file", file=sys.stderr)
        return 2

    match = dictionary.lookup(args.word)
    if match is None:
        print(f"dic: no entry for {args.word!r}; did you mean:", file=sys.stderr)
        for suggestion in dictionary.suggest(args.word):
            print(f"  {suggestion}", file=sys.stderr)
        return 1

    if args.html:
        print(match.html)
        return 0

    Console(highlight=False, file=sys.stdout).print(
        render_entries(parse_entries(match.html))
    )
    return 0


def run() -> None:
    sys.exit(main())
