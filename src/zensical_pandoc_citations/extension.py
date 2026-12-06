"""Python-Markdown extension: pandoc-style citations, per-page bibliography."""

from __future__ import annotations

import logging
import re
from importlib.resources import files
from pathlib import Path
from typing import Any

from markdown import Extension, Markdown
from markdown.preprocessors import Preprocessor

from zensical_pandoc_citations.render import bib_keys, render

log = logging.getLogger(__name__)

MARKER = "<!-- bibliography -->"
CSS_NONE = "none"
_TOOLTIPS_CSS = (
    files("zensical_pandoc_citations")
    .joinpath("tooltips.css")
    .read_text(encoding="utf-8")
)


def bundled_css() -> dict[str, str]:
    """Return the bundled bibliography stylesheets, by name."""
    return {
        f.name.removesuffix(".css"): f.read_text(encoding="utf-8")
        for f in files("zensical_pandoc_citations").joinpath("css").iterdir()
        if f.name.endswith(".css")
    }


# pandoc's citation links, and its bibliography entries, with --wrap=none.
_CITE_LINK = 'role="doc-biblioref"'
_ENTRY = re.compile(
    r'(<div id="ref-[^"]+" class="csl-entry" role="listitem">)\n(.*?)\n</div>',
    re.DOTALL,
)

# pandoc citation keys: start alphanumeric or _, internal punctuation allowed
# only when followed by an alphanumeric.
_KEY = r"[\w](?:[\w]|[:.#$%&\-+?<>~/](?=[\w]))*"
# A key inside a bracketed group: after start, whitespace or ';', optionally
# author-suppressed with '-'.
_KEY_REF = re.compile(rf"(?:^|(?<=[\s;]))-?@({_KEY})")
# A bracketed span, not an image, link text, link reference or footnote.
_BRACKETS = re.compile(r"(?<![!\\\]])\[([^\[\]\n]+)\](?![(\[{])")
# The label of a link reference or footnote definition, which only ever opens
# a line; indented, since definitions nest inside admonitions, tabs and lists.
_DEFINITION = re.compile(r"^\s*\[[^\[\]\n]+\]:")
# Spans to leave alone: code, and inline math as arithmatex reads it.
_VERBATIM = re.compile(
    r"(`+).+?\1"
    r"|\$\$.+?\$\$"
    r"|(?<![\\$])\$(?![\s$]).*?(?<![\s\\])\$"
    r"|\\\(.+?\\\)"
)
# Fences at any indent, since they nest inside admonitions, tabs and lists.
_FENCE = re.compile(r"^\s*(`{3,}|~{3,}|\$\$\s*$)")
_PLACEHOLDER = re.compile("\x02zrcite\\d+\x03")


def _add_tooltips(citation: str) -> str:
    """Give a citation's links the class Zensical shows footnote tooltips for.

    With the ``content.footnote.tooltips`` feature, Zensical's theme shows a
    tooltip on any ``a.footnote-ref``, filled with the child elements of the
    element its ``href`` points to: here, the bibliography entry.
    """
    return citation.replace(_CITE_LINK, f'class="footnote-ref" {_CITE_LINK}')


def _wrap_entries(bibliography: str) -> str:
    """Wrap each bibliography entry's contents in one ``div``.

    The theme's tooltip copies only the entry's child elements, so without
    the wrapper an author-date entry's bare text would be dropped.
    """
    return _ENTRY.sub(r'\1\n<div class="csl-entry-body">\2</div>\n</div>', bibliography)


class CitationError(ValueError):
    """A page cites a key that is not in the bibliography, with ``strict``."""


def _placeholder(i: int) -> str:
    return f"\x02zrcite{i}\x03"


class CitationPreprocessor(Preprocessor):
    """Render a page's citations and place its bibliography.

    Runs before Python-Markdown parses blocks, swapping each citation group
    for stashed HTML, so the rest of the pipeline sees opaque placeholders.
    """

    def __init__(self, md: Markdown, ext: CitationExtension) -> None:
        """Bind the preprocessor to its extension's configuration."""
        super().__init__(md)
        self.ext = ext

    def run(self, lines: list[str]) -> list[str]:
        """Return the page's lines with citations and bibliography in place."""
        groups: list[str] = []
        out: list[str] = []
        marker_at: int | None = None
        fence: str | None = None

        for line in lines:
            if m := _FENCE.match(line):
                tok = m.group(1).strip()
                if fence is None:
                    fence = tok
                elif tok[0] == fence[0] and len(tok) >= len(fence):
                    fence = None
                out.append(line)
            elif fence is not None:
                out.append(line)
            elif line.strip() == MARKER and marker_at is None:
                marker_at = len(out)
                out.append("")
            else:
                out.append(self._collect(line, groups))

        if not groups:
            return out

        self._check_keys(groups)
        rendered = render(
            groups,
            bibliography=self.ext.bibliography,
            csl=self.ext.csl,
            pandoc=self.ext.pandoc,
        )
        citations, bib = rendered.citations, rendered.bibliography
        css = [self.ext.css]
        if self.ext.tooltips:
            citations = [_add_tooltips(c) for c in citations]
            bib = _wrap_entries(bib)
            css.append(_TOOLTIPS_CSS)
        if any(css):
            bib = "<style>\n" + "".join(css) + "</style>\n" + bib
        stash = self.md.htmlStash
        cites = {_placeholder(i): stash.store(c) for i, c in enumerate(citations)}
        out = [_PLACEHOLDER.sub(lambda m: cites[m.group(0)], ln) for ln in out]
        block = ["", stash.store(bib), ""]
        if not rendered.bibliography:
            block = [""]
        if marker_at is None:
            out.extend(block)
        else:
            out[marker_at : marker_at + 1] = block
        # A trailing blank line leaves "\n" inside the last <p>, and
        # RawHtmlPostprocessor then fails to unwrap the block-level stash.
        while out and not out[-1].strip():
            out.pop()
        return out

    def _collect(self, line: str, groups: list[str]) -> str:
        """Swap citation groups outside code and math for placeholders."""
        definition = _DEFINITION.match(line)
        pos = definition.end() if definition else 0
        parts: list[str] = [line[:pos]]
        for span in _VERBATIM.finditer(line, pos):
            parts.append(self._swap(line[pos : span.start()], groups))
            parts.append(span.group(0))
            pos = span.end()
        parts.append(self._swap(line[pos:], groups))
        return "".join(parts)

    @staticmethod
    def _swap(text: str, groups: list[str]) -> str:
        def repl(m: re.Match[str]) -> str:
            if not _KEY_REF.search(m.group(1)):
                return m.group(0)
            groups.append(m.group(0))
            return _placeholder(len(groups) - 1)

        return _BRACKETS.sub(repl, text)

    def _check_keys(self, groups: list[str]) -> None:
        cited = {k for g in groups for k in _KEY_REF.findall(g[1:-1])}
        missing = sorted(cited - self.ext.keys)
        if not missing:
            return
        msg = f"citation keys not in {self.ext.bibliography}: {', '.join(missing)}"
        if self.ext.strict:
            raise CitationError(msg)
        log.warning(msg)


class CitationExtension(Extension):
    """Pandoc-style citations and a per-page bibliography.

    Config:
        bibliography: The ``.bib`` file, relative to the working directory.
        csl: A CSL style file; empty for pandoc's ``chicago-author-date``.
        pandoc: The pandoc binary; empty for the one ``pypandoc-binary``
            bundles.
        strict: Raise `CitationError` on an unknown key instead of logging a
            warning. Zensical's ``--strict`` does not see Python warnings, so
            this is the way to fail a build on one.
        css: The bundled stylesheet to put in a ``<style>`` element before
            the bibliography, or ``"none"``. ``"default"`` spaces the entries
            and lays out hanging-indent and numeric styles. Bundled rules have
            zero specificity, so a site's own CSS overrides them.
        tooltips: Show each cited entry in a tooltip over its citation, by
            reusing Zensical's footnote tooltips; needs the theme feature
            ``content.footnote.tooltips``.
    """

    def __init__(self, **kwargs: Any) -> None:
        """Read the configuration and scan the bibliography for its keys.

        Raises:
            FileNotFoundError: If the bibliography or CSL file is missing.
            ValueError: If ``css`` names no bundled stylesheet.
        """
        self.config = {
            "bibliography": ["refs.bib", "BibTeX/BibLaTeX file"],
            "csl": ["", "CSL style file; empty for chicago-author-date"],
            "pandoc": ["", "pandoc binary; empty for the bundled one"],
            "strict": [False, "Fail on unknown citation keys instead of warning"],
            "css": ["default", 'Bundled bibliography stylesheet, or "none"'],
            "tooltips": [True, "Show cited entries in Zensical footnote tooltips"],
        }
        super().__init__(**kwargs)
        self.bibliography = Path(self.getConfig("bibliography"))
        if not self.bibliography.is_file():
            raise FileNotFoundError(f"bibliography not found: {self.bibliography}")
        csl = self.getConfig("csl")
        self.csl = Path(csl) if csl else None
        if self.csl is not None and not self.csl.is_file():
            raise FileNotFoundError(f"CSL style not found: {self.csl}")
        self.pandoc: str | None = self.getConfig("pandoc") or None
        self.strict = bool(self.getConfig("strict"))
        name = self.getConfig("css")
        bundled = bundled_css()
        if name != CSS_NONE and name not in bundled:
            choices = ", ".join(repr(n) for n in [*sorted(bundled), CSS_NONE])
            raise ValueError(f"unknown css {name!r}; choose from {choices}")
        self.css = bundled.get(name, "")
        self.tooltips = bool(self.getConfig("tooltips"))
        self.keys = bib_keys(self.bibliography)

    def extendMarkdown(self, md: Markdown) -> None:
        """Register the preprocessor.

        Priority 27 is above ``HtmlBlockPreprocessor`` (20), so the marker
        comment is still plain text, and above fenced code (25).
        """
        md.preprocessors.register(
            CitationPreprocessor(md, self), "zensical_pandoc_citations", 27
        )


def makeExtension(**kwargs: Any) -> CitationExtension:
    """Entry point Python-Markdown calls for ``zensical_pandoc_citations`` in config."""
    return CitationExtension(**kwargs)
