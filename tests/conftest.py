from pathlib import Path

import markdown
import pytest

DATA = Path(__file__).parent / "data"
BIB = DATA / "refs.bib"


@pytest.fixture
def md():
    def convert(text: str, style: str | None = "apa", **config) -> str:
        cfg = {"bibliography": str(BIB), **config}
        if style:
            cfg["csl"] = str(DATA / f"{style}.csl")
        return markdown.markdown(
            text,
            extensions=["fenced_code", "zensical_pandoc_citations"],
            extension_configs={"zensical_pandoc_citations": cfg},
        )

    return convert
