"""Build a real Zensical site with the extension, as a user would."""

import shutil
import subprocess
import sys

import pytest

from .conftest import DATA

pytest.importorskip("zensical")

CONFIG = """\
[project]
site_name = "test"

[project.markdown_extensions.admonition]
[project.markdown_extensions.pymdownx.details]
[project.markdown_extensions.pymdownx.superfences]
[project.markdown_extensions.pymdownx.tabbed]
alternate_style = true
[project.markdown_extensions.pymdownx.arithmatex]
generic = true

[project.markdown_extensions.zensical_pandoc_citations]
bibliography = "refs.bib"
csl = "apa.csl"
"""

PAGE = """\
# Calibration

Bayesian calibration [@Kennedy2001_Bayesian_Calibration_Computer].

!!! note
    In an admonition [@Cleary2021_Calibrate_Emulate_Sample].

=== "Tab"

    ```
    [@NotACitation]
    ```

Math $a[@b]$ stays put.

## References

<!-- bibliography -->

## Appendix
"""


def build(site, *args):
    return subprocess.run(
        [sys.executable, "-m", "zensical", "build", "--clean", *args],
        cwd=site,
        capture_output=True,
        text=True,
    )


@pytest.fixture
def site(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "zensical.toml").write_text(CONFIG, encoding="utf-8")
    shutil.copy(DATA / "refs.bib", tmp_path)
    shutil.copy(DATA / "apa.csl", tmp_path)
    (tmp_path / "docs" / "index.md").write_text(PAGE, encoding="utf-8")
    return tmp_path


def test_build(site):
    proc = build(site)
    assert proc.returncode == 0, proc.stderr
    html = (site / "site" / "index.html").read_text(encoding="utf-8")
    assert html.count('class="citation"') == 2
    assert "NotACitation" in html
    assert "NotACitation?" not in html
    assert (
        html.index('id="references"')
        < html.index('id="refs"')
        < html.index('id="appendix"')
    )
    assert "<!-- bibliography -->" not in html
    assert html.count('class="footnote-ref"') == 2


def test_theme_still_has_footnote_tooltips(site):
    """Fail when a Zensical release changes what footnote tooltips look for.

    Citation tooltips rely on the theme's script matching ``.footnote-ref``
    under the ``content.footnote.tooltips`` feature.
    """
    assert build(site).returncode == 0
    (bundle,) = (site / "site" / "assets" / "javascripts").glob("bundle.*.js")
    js = bundle.read_text(encoding="utf-8")
    assert '".footnote-ref"' in js
    assert '"content.footnote.tooltips"' in js


def test_strict_config_fails_build_on_unknown_key(site):
    (site / "docs" / "typo.md").write_text("[@Typo2001]\n", encoding="utf-8")
    assert build(site).returncode == 0
    with (site / "zensical.toml").open("a", encoding="utf-8") as f:
        f.write("strict = true\n")
    proc = build(site)
    assert proc.returncode != 0
    assert "Typo2001" in proc.stdout + proc.stderr
