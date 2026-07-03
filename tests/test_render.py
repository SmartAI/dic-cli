from dic.parse import Entry, Sense
from dic.render import render_entries


def make_entry():
    return Entry(
        headword="bank",
        pron="bæŋk",
        pos="noun",
        senses=[
            Sense(
                number="1",
                signpost="place for money",
                grammar="[countable]",
                definition="a business that keeps and lends money",
                examples=["We have very little money in the bank."],
            ),
            Sense(number="2", definition="land along the side of a river"),
        ],
    )


def test_renders_head_senses_examples():
    plain = render_entries([make_entry()]).plain
    assert "bank" in plain
    assert "/bæŋk/" in plain
    assert "noun" in plain
    assert "1" in plain and "2" in plain
    assert "PLACE FOR MONEY" in plain
    assert "[countable]" in plain
    assert "a business that keeps and lends money" in plain
    assert "We have very little money in the bank." in plain


def test_multiple_entries_are_separated():
    plain = render_entries([make_entry(), Entry(headword="bank", pos="verb")]).plain
    assert plain.count("bank") >= 2
    assert "verb" in plain


def test_fallback_text_rendered_verbatim():
    plain = render_entries([Entry(fallback_text="raw definition text")]).plain
    assert "raw definition text" in plain


def test_sense_without_number_gets_bullet():
    plain = render_entries([Entry(headword="x", senses=[Sense(definition="d")])]).plain
    assert "•" in plain
