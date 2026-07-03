from pathlib import Path

import pytest

from dic.mdx import DictionaryError, Match, MdxDictionary, resolve_links

MDX_PATH = Path.home() / "Library/Eudb_en/longman6.mdx"
needs_mdx = pytest.mark.skipif(not MDX_PATH.exists(), reason="longman6.mdx not present")


def fake_fetch(records):
    def fetch(word):
        html = records.get(word)
        return Match(word, html) if html is not None else None

    return fetch


class TestResolveLinks:
    def test_plain_entry_passes_through(self):
        fetch = fake_fetch({"run": "<span>run</span>"})
        assert resolve_links("run", fetch) == Match("run", "<span>run</span>")

    def test_follows_link_redirect(self):
        fetch = fake_fetch({"ran": "@@@LINK=run\r\n\x00", "run": "<span>run</span>"})
        assert resolve_links("ran", fetch) == Match("run", "<span>run</span>")

    def test_missing_word_returns_none(self):
        assert resolve_links("nope", fake_fetch({})) is None

    def test_dangling_link_returns_none(self):
        assert resolve_links("ran", fake_fetch({"ran": "@@@LINK=gone"})) is None

    def test_redirect_loop_stops(self):
        fetch = fake_fetch({"a": "@@@LINK=b", "b": "@@@LINK=a"})
        assert resolve_links("a", fetch) is None


def test_missing_file_raises_dictionary_error(tmp_path):
    with pytest.raises(DictionaryError):
        MdxDictionary(tmp_path / "absent.mdx")


@pytest.fixture(scope="module")
def d():
    return MdxDictionary(MDX_PATH)


@needs_mdx
class TestRealDictionary:
    def test_exact_lookup(self, d):
        match = d.lookup("serendipity")
        assert match.word == "serendipity"
        assert "hwd" in match.html

    def test_case_insensitive_lookup(self, d):
        assert d.lookup("SERENDIPITY").word == "serendipity"

    def test_unknown_word_returns_none(self, d):
        assert d.lookup("zzzznotaword") is None

    def test_suggest_prefix(self, d):
        suggestions = d.suggest("serendip")
        assert "serendipity" in suggestions
        assert len(suggestions) <= 10

    def test_suggest_neighbors_when_no_prefix_match(self, d):
        assert d.suggest("serendipityx") != []
