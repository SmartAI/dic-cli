# Test fixtures

The parser tests use raw entry HTML captured from a real LDOCE6 `longman6.mdx`.
That content is copyrighted (Pearson), so the `.html` files are **not
distributed** with this repository — the tests that need them skip
automatically when they're absent.

If you own the dictionary, regenerate them with:

```sh
uv run dic --html serendipity > tests/fixtures/serendipity.html
uv run dic --html bank > tests/fixtures/bank.html
```

They are gitignored; keep it that way.
