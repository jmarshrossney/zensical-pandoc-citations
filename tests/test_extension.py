import logging
import re

import pytest

from zensical_pandoc_citations import CitationError, CitationExtension

from .conftest import BIB

KENNEDY = "Kennedy2001_Bayesian_Calibration_Computer"
CLEARY = "Cleary2021_Calibrate_Emulate_Sample"
GI_A = "GarbunoInigo2020_Affine_Invariant_Interacting"
GI_B = "GarbunoInigo2020_Interacting_Langevin_Diffusions"
O_HAGAN = "O\u2019Hagan"  # pandoc typesets the apostrophe


def text(html: str) -> str:
    return re.sub(r"<[^>]+>", "", html)


def entry_ids(html: str) -> list[str]:
    return re.findall(r'id="ref-([^"]+)"', html)


def test_author_date_inline_and_bibliography(md):
    html = md(f"Calibration [@{KENNEDY}] and later [see @{CLEARY}, p. 3].")
    assert f"(Kennedy &amp; {O_HAGAN}, 2001)" in text(html)
    assert "(see Cleary et al., 2021, p. 3)" in text(html)
    assert f'href="#ref-{KENNEDY}"' in html
    assert entry_ids(html) == [CLEARY, KENNEDY]  # only cited, sorted by style
    assert 'href="https://doi.org/10.1111/1467-9868.00294"' in html
    assert html.rstrip().endswith("</div>")  # no marker: appended at the end
    assert "<p><div" not in html


def test_numeric_style_numbers_in_document_order(md):
    html = md(f"First [@{KENNEDY}], then [@{CLEARY}], again [@{KENNEDY}].", "ieee")
    cites = re.findall(r'<span class="citation"[^>]*>(.*?)</span>', html)
    assert [text(c) for c in cites] == ["[1]", "[2]", "[1]"]
    assert entry_ids(html) == [KENNEDY, CLEARY]


def test_disambiguates_across_the_page(md):
    # Same first author and year: APA adds names rather than 2020a/2020b.
    html = text(md(f"[@{GI_A}] and [@{GI_B}; @{GI_A}]", "apa"))
    assert "Garbuno-Inigo, Nüsken, et al., 2020" in html
    assert "Garbuno-Inigo, Hoffmann, et al., 2020" in html


def test_suppress_author(md):
    html = md(f"Kennedy and {O_HAGAN} [-@{KENNEDY}] showed this.")
    assert "showed this" in html
    assert "(2001)" in text(html)


def test_marker_places_bibliography(md):
    html = md(
        f"Text [@{KENNEDY}].\n\n## References\n\n<!-- bibliography -->\n\n"
        "## Appendix\n\nMore."
    )
    assert html.index("References") < html.index('id="refs"') < html.index("Appendix")
    assert "<!-- bibliography -->" not in html
    assert "<p><div" not in html


def test_default_css_precedes_bibliography(md):
    html = md(f"Text [@{KENNEDY}].")
    assert html.index("<style>") < html.index(".csl-entry") < html.index('id="refs"')
    assert "<p><style>" not in html


def test_css_can_be_turned_off(md):
    html = md(f"Text [@{KENNEDY}].", css="none", tooltips=False)
    assert "<style>" not in html
    assert 'id="refs"' in html


def test_unknown_css_lists_the_choices():
    with pytest.raises(ValueError, match=r"'default', 'none'"):
        CitationExtension(bibliography=str(BIB), css="fancy")


@pytest.mark.parametrize("style", ["apa", "ieee"])
def test_tooltips(md, style):
    html = md(f"Text [@{KENNEDY}; @{CLEARY}].", style=style)
    assert html.count('class="footnote-ref"') == 2
    entries = re.findall(
        r'<div id="ref-[^"]+" class="csl-entry" role="listitem">\n(.*)\n</div>', html
    )
    assert len(entries) == 2
    for entry in entries:
        assert entry.startswith('<div class="csl-entry-body">')
        assert entry.endswith("</div>")
    assert ".citation .footnote-ref" in html


def test_tooltips_without_default_css(md):
    html = md(f"Text [@{KENNEDY}].", css="none")
    assert 'class="footnote-ref"' in html
    assert ".citation .footnote-ref" in html
    assert "hanging-indent" not in html.split("</style>")[0]


def test_tooltips_can_be_turned_off(md):
    html = md(f"Text [@{KENNEDY}].", tooltips=False)
    assert "footnote-ref" not in html
    assert "csl-entry-body" not in html


def test_no_css_without_bibliography(md):
    assert "<style>" not in md("No citations.")


def test_code_is_left_alone(md):
    html = md(f"Inline `[@{KENNEDY}]` and\n\n```\n[@{CLEARY}]\n```\n")
    assert f"[@{KENNEDY}]" in html
    assert f"[@{CLEARY}]" in html
    assert 'id="refs"' not in html


@pytest.mark.parametrize(
    "src",
    [
        "Math $a[@b]$ here.",
        "Math \\(a[@b]\\) here.",
        "$$\nx[@b]\n$$",
        "!!! note\n    ~~~\n    [@b]\n    ~~~",
        "- item\n\n    ```\n    [@b]\n    ```",
        "[mail me](mailto:someone@example.org)",
        "[contact someone@example.org]",
        "![alt @x](img.png)",
        "[label]: https://example.org/@x",
        "[@b]: https://example.org",
        "!!! note\n    [@b]: https://example.org",
        "Plain [brackets] here.",
    ],
)
def test_non_citations_untouched(md, src):
    html = md(src)
    assert 'id="refs"' not in html
    assert 'class="citation"' not in html


@pytest.mark.parametrize(
    "src",
    [
        f"See [@{KENNEDY}]: a colon after a citation.",
        f"- [@{KENNEDY}]: a list item opening with a citation.",
        f"Text.[^1]\n\n[^1]: A footnote citing [@{KENNEDY}].",
    ],
)
def test_citation_before_colon(md, src):
    html = md(src)
    assert entry_ids(html) == [KENNEDY]
    assert f"@{KENNEDY}" not in html


def test_page_without_citations_drops_marker(md):
    html = md("No citations.\n\n<!-- bibliography -->\n")
    assert "bibliography" not in html
    assert 'id="refs"' not in html


def test_unknown_key_warns(md, caplog):
    with caplog.at_level(logging.WARNING, logger="zensical_pandoc_citations"):
        html = md(f"[@{KENNEDY}; @Nobody1999]")
    assert "Nobody1999" in caplog.text
    assert entry_ids(html) == [KENNEDY]


def test_only_unknown_keys_renders_without_bibliography(md, caplog):
    with caplog.at_level(logging.WARNING, logger="zensical_pandoc_citations"):
        html = md("See [@Nobody1999].")
    assert "Nobody1999" in caplog.text
    assert 'class="citation"' in html
    assert 'id="refs"' not in html


def test_unknown_key_strict_raises(md):
    with pytest.raises(CitationError, match="Nobody1999"):
        md("[@Nobody1999]", strict=True)


def test_default_style_without_csl(md):
    html = md(f"[@{KENNEDY}]", style=None)
    assert f"(Kennedy and {O_HAGAN} 2001)" in text(html)  # chicago-author-date


def test_missing_bibliography(tmp_path):
    with pytest.raises(FileNotFoundError, match="bibliography"):
        CitationExtension(bibliography=str(tmp_path / "nope.bib"))


def test_missing_csl(tmp_path):
    with pytest.raises(FileNotFoundError, match="CSL"):
        CitationExtension(bibliography=str(BIB), csl=str(tmp_path / "nope.csl"))
