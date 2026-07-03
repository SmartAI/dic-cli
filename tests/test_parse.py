from pathlib import Path

import pytest

from dic.parse import Entry, parse_entries

FIXTURES = Path(__file__).parent / "fixtures"

needs_fixtures = pytest.mark.skipif(
    not (FIXTURES / "serendipity.html").exists(),
    reason="LDOCE6 fixtures not present (copyrighted content, not distributed; "
    "see tests/fixtures/README.md)",
)


def load(name):
    return (FIXTURES / name).read_text()


@needs_fixtures
class TestSerendipity:
    def test_single_entry_head(self):
        (entry,) = parse_entries(load("serendipity.html"))
        assert entry.headword == "serendipity"
        assert entry.pron == "ˌserənˈdɪpəti"
        assert entry.pos == "noun"
        assert entry.fallback_text == ""

    def test_single_sense_definition(self):
        (entry,) = parse_entries(load("serendipity.html"))
        assert len(entry.senses) == 1
        assert "discoveries are made by accident" in entry.senses[0].definition


@needs_fixtures
class TestBank:
    def test_two_top_level_entries(self):
        entries = parse_entries(load("bank.html"))
        assert [e.headword for e in entries] == ["bank", "bank"]
        assert [e.pos for e in entries] == ["noun", "verb"]

    def test_noun_senses(self):
        noun = parse_entries(load("bank.html"))[0]
        assert len(noun.senses) == 10
        first = noun.senses[0]
        assert first.number == "1"
        assert first.signpost == "place for money"
        assert "keeps and lends money" in first.definition

    def test_examples_exclude_collocation_boxes(self):
        first = parse_entries(load("bank.html"))[0].senses[0]
        assert "We have very little money in the bank." in first.examples
        assert len(first.examples) == 4


class TestFallback:
    def test_unstructured_html_falls_back_to_text(self):
        (entry,) = parse_entries("<p>plain <b>definition</b> text</p>")
        assert entry.fallback_text == "plain definition text"
        assert entry.headword == ""

    def test_never_raises_on_garbage(self):
        (entry,) = parse_entries("\x00\x01<<<not html")
        assert isinstance(entry, Entry)
