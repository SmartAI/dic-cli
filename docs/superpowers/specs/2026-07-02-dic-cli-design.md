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

Query the MDX directly on every invocation — no cache, no daemon.

**Amended 2026-07-02 during planning:** the original design called for a
cached SQLite keyword index. Measurement against the real file showed a full
cold lookup (Python startup + key-section parse + record decompress) takes
~100 ms for `longman6.mdx` (52,746 keys, MDX v2.0, zlib): the MDX key section
is cheap to parse, so the index solved a problem that doesn't exist. Dropped
per YAGNI.

- **Each lookup:** parse the MDX key section in memory → find keyword →
  seek into the MDX → decompress only that record block → HTML → parse →
  render ANSI.

## Components

```
src/dic/
  cli.py       argument parsing, wiring, exit codes
  mdx.py       MdxDictionary: key lookup (exact/ci/@@@LINK), record fetch, suggestions
  parse.py     LDOCE6 HTML → structured Entry (senses, defs, examples, IPA)
  render.py    Entry → ANSI terminal output (rich)
```

- **Libraries:** `mdict-utils` (MDX binary format — chosen over `readmdict`,
  whose package `__init__` hard-exits when the optional LZO C library is
  absent; mdict-utils bundles a tolerant fork of the same reader plus a
  per-record fetch helper), `beautifulsoup4` (HTML), `rich` (terminal
  rendering).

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
- Parser failure on an entry → fall back to generic text extraction, never a
  traceback for the user.

## Testing

- Fixtures: raw HTML of a handful of real LDOCE6 entries (simple word,
  multi-sense word, multi-POS word, `@@@LINK` redirect) captured to
  `tests/fixtures/`.
- Unit tests: parser (HTML → Entry) and renderer (Entry → text) against
  fixtures.
- End-to-end tests against the real MDX (skipped if the file is absent):
  found word, case-insensitive hit, not-found suggestions. (`@@@LINK`
  following is unit-tested with a synthetic fixture — LDOCE6 itself stores
  inflections as full entries, so the real file exercises no redirects.)

## Packaging

- `pyproject.toml` with a `dic` console-script entry point; installable via
  `pipx install .` / `uv tool install .`.
