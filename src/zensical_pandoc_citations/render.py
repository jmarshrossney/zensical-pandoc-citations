"""Render citation groups and a bibliography with pandoc's citeproc."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

_ENTRY_KEY = re.compile(r"^\s*@(\w+)\s*[{(]\s*([^,\s]+)\s*,", re.MULTILINE)
_NON_ENTRIES = {"string", "comment", "preamble"}
_REFS_START = '<div id="refs"'


class PandocError(RuntimeError):
    """Pandoc failed, or its output did not have the expected shape."""


def bib_keys(path: Path) -> set[str]:
    """Return the entry keys in a BibTeX/BibLaTeX file.

    A regex scan rather than a parse: enough to report unknown keys before
    pandoc sees them, without depending on a BibTeX parser.

    Args:
        path: The ``.bib`` file.

    Returns:
        Every entry key, excluding ``@string``, ``@comment`` and
        ``@preamble`` blocks.
    """
    text = path.read_text(encoding="utf-8")
    return {
        key
        for kind, key in _ENTRY_KEY.findall(text)
        if kind.lower() not in _NON_ENTRIES
    }


def default_pandoc() -> str:
    """Return the path to the pandoc binary bundled by ``pypandoc-binary``."""
    import pypandoc

    return pypandoc.get_pandoc_path()


@dataclass(frozen=True)
class Rendered:
    """The HTML pandoc produced for one page.

    Attributes:
        citations: One ``span.citation`` element per citation group, in the
            order the groups were given.
        bibliography: The ``div#refs`` element, or an empty string if no
            cited key was found in the bibliography.
    """

    citations: list[str]
    bibliography: str


def render(
    groups: list[str],
    *,
    bibliography: Path,
    csl: Path | None = None,
    pandoc: str | None = None,
) -> Rendered:
    """Render a page's citation groups, in document order, in one pandoc call.

    Rendering them together is what makes numeric styles number in order and
    author-date styles disambiguate entries across the whole page.

    Args:
        groups: Each citation group's full bracketed source, such as
            ``"[see @a, p. 3; @b]"``.
        bibliography: The ``.bib`` file.
        csl: A CSL style file; pandoc's ``chicago-author-date`` if ``None``.
        pandoc: The pandoc binary; the bundled one if ``None``.

    Returns:
        The rendered citations and bibliography.

    Raises:
        PandocError: If pandoc exits non-zero, or its output does not map
            one paragraph to one citation group.
    """
    if not groups:
        return Rendered([], "")
    # One group per paragraph; --wrap=none keeps each <p> on one line.
    stub = "\n\n".join(groups) + "\n"
    cmd = [
        pandoc or default_pandoc(),
        "--from=markdown",
        "--to=html",
        "--wrap=none",
        "--citeproc",
        f"--bibliography={bibliography}",
        "--metadata=link-citations:true",
    ]
    if csl is not None:
        cmd.append(f"--csl={csl}")
    proc = subprocess.run(
        cmd, input=stub, capture_output=True, text=True, encoding="utf-8"
    )
    if proc.returncode != 0:
        raise PandocError(proc.stderr.strip())
    out = proc.stdout
    # No refs block when every cited key is unknown.
    split = out.find(_REFS_START)
    if split < 0:
        split = len(out)
    body, refs = out[:split], out[split:].strip()
    paras = [ln for ln in body.splitlines() if ln.strip()]
    if len(paras) != len(groups) or not all(
        p.startswith("<p>") and p.endswith("</p>") for p in paras
    ):
        raise PandocError(
            "pandoc output did not map one-to-one onto citation groups:\n" + body
        )
    return Rendered([p[3:-4] for p in paras], refs)
