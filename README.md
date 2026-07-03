# dic

Terminal dictionary lookup over MDX files (built for Eudic's LDOCE6 on macOS).

## Install

    uv tool install .

## Usage

    dic serendipity            # rendered entry
    dic --html serendipity     # raw entry HTML (parser debugging)
    dic --dict /path/to/other.mdx word
    DIC_MDX_PATH=/path/to/other.mdx dic word

Default dictionary: `~/Library/Eudb_en/longman6.mdx`.

Exit codes: 0 found · 1 not found (suggestions on stderr) · 2 config/usage error.

## Development

    uv sync
    uv run pytest
