from pathlib import Path

import pytest

from dic.cli import main

MDX_PATH = Path.home() / "Library/Eudb_en/longman6.mdx"
needs_mdx = pytest.mark.skipif(not MDX_PATH.exists(), reason="longman6.mdx not present")


def test_missing_dictionary_exits_2(tmp_path, capsys):
    assert main(["--dict", str(tmp_path / "absent.mdx"), "word"]) == 2
    err = capsys.readouterr().err
    assert "absent.mdx" in err
    assert "DIC_MDX_PATH" in err


def test_env_var_used_when_no_flag(tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("DIC_MDX_PATH", str(tmp_path / "envdict.mdx"))
    assert main(["word"]) == 2
    assert "envdict.mdx" in capsys.readouterr().err


@needs_mdx
class TestRealLookups:
    def test_found_word_renders_and_exits_0(self, capsys):
        assert main(["serendipity"]) == 0
        out = capsys.readouterr().out
        assert "serendipity" in out
        assert "discoveries are made by accident" in out

    def test_html_flag_dumps_raw_html(self, capsys):
        assert main(["--html", "serendipity"]) == 0
        assert 'class="hwd"' in capsys.readouterr().out

    def test_not_found_prints_suggestions_exits_1(self, capsys):
        assert main(["serendipzzz"]) == 1
        err = capsys.readouterr().err
        assert "no entry" in err
        assert "serendipity" in err
