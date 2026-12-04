"""Pandoc-rendered citations and per-page bibliographies for Zensical.

A Python-Markdown extension, configured in ``zensical.toml``:

```toml
[project.markdown_extensions.zensical_pandoc_citations]
bibliography = "refs.bib"
csl = "styles/apa.csl"
```

Each page's ``[@key]`` citations are rendered by pandoc's citeproc in one
call, and the page's bibliography is placed at ``<!-- bibliography -->``, or
appended to the page if there is no marker.
"""

from zensical_pandoc_citations.extension import (
    CitationError,
    CitationExtension,
    makeExtension,
)
from zensical_pandoc_citations.render import PandocError

__all__ = ["CitationError", "CitationExtension", "PandocError", "makeExtension"]
