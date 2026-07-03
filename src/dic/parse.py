"""Parse LDOCE6-style MDX entry HTML into structured data."""

from __future__ import annotations

from dataclasses import dataclass, field

from bs4 import BeautifulSoup
from bs4.element import Tag


@dataclass
class Sense:
    number: str = ""
    signpost: str = ""
    grammar: str = ""
    definition: str = ""
    examples: list[str] = field(default_factory=list)


@dataclass
class Entry:
    headword: str = ""
    pron: str = ""
    pos: str = ""
    grammar: str = ""
    register: str = ""
    senses: list[Sense] = field(default_factory=list)
    fallback_text: str = ""


def _text(tag: Tag | None) -> str:
    if tag is None:
        return ""
    return " ".join(tag.get_text(" ", strip=True).split())


def _find_own(scope: Tag, cls: str, boundary_cls: str) -> Tag | None:
    """First descendant of `scope` with class `cls` whose nearest
    `boundary_cls` ancestor is `scope` itself (skips popups/nested scopes)."""
    for tag in scope.find_all("span", class_=cls):
        if tag.find_parent("span", class_=boundary_cls) is scope:
            return tag
    return None


def _parse_sense(sense: Tag) -> Sense:
    examples = [
        _text(e)
        for e in sense.find_all("span", class_="example")
        if e.find_parent("span", class_="sense") is sense
        and e.find_parent(class_="expandable") is None
    ]
    return Sense(
        number=_text(_find_own(sense, "sensenum", "sense")),
        signpost=_text(_find_own(sense, "signpost", "sense")),
        grammar=_text(_find_own(sense, "gram", "sense")),
        definition=_text(_find_own(sense, "def", "sense")),
        examples=examples,
    )


def _parse_entry(entry: Tag) -> Entry:
    senses = [
        _parse_sense(s)
        for s in entry.find_all("span", class_="sense")
        if s.find_parent("span", class_="entry") is entry
    ]
    return Entry(
        headword=_text(_find_own(entry, "hwd", "entry")),
        pron=_text(_find_own(entry, "pron", "entry")),
        pos=_text(_find_own(entry, "pos", "entry")),
        grammar=_text(_find_own(entry, "gram", "entry")),
        register=_text(_find_own(entry, "registerlab", "entry")),
        senses=senses,
    )


def parse_entries(html: str) -> list[Entry]:
    try:
        soup = BeautifulSoup(html, "html.parser")
        top = [
            e
            for e in soup.find_all("span", class_="entry")
            if e.find_parent("span", class_="entry") is None
        ]
        entries = [_parse_entry(e) for e in top]
        entries = [e for e in entries if e.headword or e.senses]
        if entries:
            return entries
        return [Entry(fallback_text=_text(soup))]
    except Exception:
        return [Entry(fallback_text=html.strip())]
