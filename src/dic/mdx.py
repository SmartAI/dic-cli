"""Load an MDX dictionary and fetch entry HTML by keyword."""

from __future__ import annotations

import bisect
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from mdict_utils.base.readmdict import MDX
from mdict_utils.reader import get_record

LINK_PREFIX = "@@@LINK="
MAX_REDIRECTS = 5


class DictionaryError(Exception):
    """The MDX file is missing or unreadable."""


@dataclass
class Match:
    word: str
    html: str


def resolve_links(
    word: str,
    fetch: Callable[[str], Match | None],
    max_redirects: int = MAX_REDIRECTS,
) -> Match | None:
    match = fetch(word)
    for _ in range(max_redirects):
        if match is None or not match.html.startswith(LINK_PREFIX):
            return match
        target = match.html[len(LINK_PREFIX):].strip("\r\n\x00 ")
        match = fetch(target)
    return None


class MdxDictionary:
    def __init__(self, path: str | Path):
        path = Path(path)
        if not path.is_file():
            raise DictionaryError(f"dictionary file not found: {path}")
        try:
            self._mdx = MDX(str(path), "", False, None)
            key_list = self._mdx._key_list
        except Exception as exc:
            raise DictionaryError(f"cannot read {path}: {exc}") from exc
        self._positions: dict[str, int] = {}
        self._by_folded: dict[str, str] = {}
        for i, (_offset, key) in enumerate(key_list):
            word = key.decode(self._mdx._encoding or "utf-8")
            self._positions.setdefault(word, i)
            self._by_folded.setdefault(word.casefold(), word)
        self._sorted_keys = sorted(self._positions, key=str.casefold)
        self._sorted_folded = [k.casefold() for k in self._sorted_keys]

    def _fetch_record(self, position: int) -> str:
        key_list = self._mdx._key_list
        offset, key = key_list[position]
        if position + 1 < len(key_list):
            length = key_list[position + 1][0] - offset
        else:
            length = -1
        return get_record(self._mdx, key, offset, length)

    def _fetch(self, word: str) -> Match | None:
        canonical = word if word in self._positions else self._by_folded.get(word.casefold())
        if canonical is None:
            return None
        return Match(canonical, self._fetch_record(self._positions[canonical]))

    def lookup(self, word: str) -> Match | None:
        return resolve_links(word, self._fetch)

    def suggest(self, word: str, limit: int = 10) -> list[str]:
        folded = word.casefold()
        prefixed = [k for k in self._sorted_keys if k.casefold().startswith(folded)]
        if prefixed:
            return prefixed[:limit]
        i = bisect.bisect_left(self._sorted_folded, folded)
        lo = max(0, i - limit // 2)
        return self._sorted_keys[lo : lo + limit]
