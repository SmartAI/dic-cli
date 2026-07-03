"""Render parsed entries as rich terminal text."""

from __future__ import annotations

from rich.text import Text

from .parse import Entry


def render_entries(entries: list[Entry]) -> Text:
    out = Text()
    for i, entry in enumerate(entries):
        if i:
            out.append("\n")
        _render_entry(out, entry)
    return out


def _render_entry(out: Text, entry: Entry) -> None:
    if entry.fallback_text:
        out.append(entry.fallback_text + "\n")
        return
    out.append(entry.headword, style="bold")
    if entry.pron:
        out.append(f"  /{entry.pron}/", style="cyan")
    if entry.pos:
        out.append(f"  {entry.pos}", style="italic yellow")
    if entry.grammar:
        out.append(f"  {entry.grammar}", style="dim")
    if entry.register:
        out.append(f"  {entry.register}", style="dim italic")
    out.append("\n")
    for sense in entry.senses:
        out.append(f"  {sense.number or '•'} ", style="bold yellow")
        if sense.signpost:
            out.append(f"{sense.signpost.upper()}  ", style="bold magenta")
        if sense.grammar:
            out.append(f"{sense.grammar} ", style="dim")
        out.append(sense.definition + "\n")
        for example in sense.examples:
            out.append(f"      ▸ {example}\n", style="dim italic")
