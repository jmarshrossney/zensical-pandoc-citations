import pytest

from zensical_pandoc_citations import PandocError
from zensical_pandoc_citations.render import bib_keys, render

from .conftest import BIB


def test_bib_keys_skips_non_entries(tmp_path):
    bib = tmp_path / "x.bib"
    bib.write_text(
        '@string{jt = "J. Things"}\n'
        "@comment{ignored,}\n"
        "@Article{a1, title = {A}}\n"
        "  @book ( b-2 , title = {B})\n",
        encoding="utf-8",
    )
    assert bib_keys(bib) == {"a1", "b-2"}


def test_no_groups_skips_pandoc():
    out = render([], bibliography=BIB, pandoc="/nonexistent/pandoc")
    assert out.citations == []
    assert out.bibliography == ""


def test_pandoc_failure_raises(tmp_path):
    bad = tmp_path / "bad.csl"
    bad.write_text("not a style", encoding="utf-8")
    with pytest.raises(PandocError):
        render(["[@x]"], bibliography=BIB, csl=bad)


def test_unexpected_output_shape_raises():
    # A citation group pandoc reads as more than one paragraph.
    with pytest.raises(PandocError, match="one-to-one"):
        render(["[@x]\n\n[@y]"], bibliography=BIB)
