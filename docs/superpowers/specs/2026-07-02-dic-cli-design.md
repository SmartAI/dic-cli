# `dic` — Terminal Dictionary CLI over Eudic's MDX Files

**Date:** 2026-07-02
**Status:** Approved

## Problem

The user looks up English words in Eudic (macOS GUI) many times a day, but works
primarily in the terminal. Eudic exposes no scripting interface that returns
results (only a `eudic://` URL scheme that opens the GUI), so terminal lookups
must come from the same MDX dictionary files Eudic uses. The user has
**Longman Dictionary of Contemporary English 6 (LDOCE6)** at
`~/Library/Eudb_en/longman6.mdx` (162 MB) with `longman6.mdd` (1.3 GB media).

## Goal

A Python CLI, `dic <word>`, that prints a nicely rendered dictionary entry
(headword, IPA, part of speech, numbered senses, examples) directly in the
terminal and exits. No GUI, no daemon.

## Non-Goals (v1)

- Audio playback / any use of the `.mdd` media file
- Interactive TUI (the core is structured so one can be layered on later)
- Wordbook/study-list integration with Eudic
- Multi-dictionary aggregation (single MDX per invocation)

## Approach

Query the MDX directly with a cached SQLite index (chosen over full extraction
to SQLite, which duplicates data, and over a local HTTP daemon, which adds
moving parts for no single-user benefit).

- **First run:** scan the MDX's keyword blocks and store
  `keyword → record-block offsets` in a small SQLite index. Takes seconds,
  happens once.
- **Each lookup:** index hit → seek into the MDX → decompress only that record
  block → HTML → parse → render ANSI.
- **Index invalidation:** rebuild automatically when the MDX's mtime/size
  changes.

## Components

```
dic/
  cli.py       argument parsing, wiring, exit codes
  index.py     build/load the SQLite keyword index; suggestions
  mdx.py       MDX record retrieval (seek + decompress one block)
  parse.py     LDOCE6 HTML → structured Entry (senses, defs, examples, IPA)
  render.py    Entry → ANSI terminal output (rich)
```

- **Libraries:** `readmdict` (MDX binary format), `beautifulsoup4` (HTML),
  `rich` (terminal rendering). Offset-based indexing modeled on the
  `mdict-query` technique. If `readmdict`'s internals prove unsuitable for
  offset capture, fallback is caching extracted HTML per keyword in the same
  SQLite file (larger cache, same interface — decision confined to
  `index.py`/`mdx.py`).

## Lookup Logic

1. Exact match in index.
2. Case-insensitive match.
3. Follow `@@@LINK=<target>` redirects (LDOCE6 uses these for inflections,
   e.g. *ran* → *run*), with a redirect-loop guard (max 5 hops).
4. No match → print up to ~10 suggestions (prefix matches, then closest
   alphabetical neighbors) and exit non-zero.

## Rendering

- Header: headword (bold), IPA (cyan), part of speech (italic).
- Senses: numbered, definition in normal weight; grammar/register labels dimmed.
- Examples: dimmed/italic, indented under their sense.
- Unrecognized HTML structure → generic text extraction fallback so output is
  never empty.
- `--html` flag dumps the raw entry HTML for debugging the parser.

## CLI Contract

```
dic <word>              look up and render
dic --html <word>       dump raw HTML
dic --dict PATH <word>  use another MDX file (default ~/Library/Eudb_en/longman6.mdx,
                        env DIC_MDX_PATH also honored; flag > env > default)
```

Exit codes: `0` found, `1` not found (suggestions printed), `2` usage/config
error (e.g. MDX file missing).

## Error Handling

- MDX file missing/unreadable → clear message naming the path and how to set
  `--dict`/`DIC_MDX_PATH`, exit 2.
- Stale index (mtime/size mismatch) → rebuild transparently with a brief notice.
- Parser failure on an entry → fall back to generic text extraction, never a
  traceback for the user.

## Testing

- Fixtures: raw HTML of a handful of real LDOCE6 entries (simple word,
  multi-sense word, multi-POS word, `@@@LINK` redirect) captured to
  `tests/fixtures/`.
- Unit tests: parser (HTML → Entry) and renderer (Entry → text) against
  fixtures.
- End-to-end tests against the real MDX (skipped if the file is absent):
  found word, redirect, case-insensitive hit, not-found suggestions.

## Packaging

- `pyproject.toml` with a `dic` console-script entry point; installable via
  `pipx install .` / `uv tool install .`.
- Index cache lives in `~/.cache/dic/` keyed by MDX path hash.
