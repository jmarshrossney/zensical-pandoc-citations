# ADR 0001: Pandoc-rendered citations, per page, as a Markdown extension

| | |
|---|---|
| **Status** | Accepted |
| **Date** | 2026-12-03 |

Results below were measured with Zensical 0.1.2, pandoc 3.7 and 3.9, hayagriva 0.10.1 and citeproc-py 0.12.3.

## Context

Zensical has no public plugin or module API.
It is planned, first for Zensical Spark subscribers and later generally, with no date ([roadmap](https://zensical.org/roadmap/), [zensical/docs#204](https://github.com/zensical/docs/issues/204)).
Until then the only extension point is a Python-Markdown extension listed under `[project.markdown_extensions]`.

Tested in Zensical 0.1.2:

- A third-party Markdown extension runs, and receives its configuration from `zensical.toml`.
- It does not receive the page's front matter: `md.Meta` is `None`.
- Pages render in one process, but unchanged pages are served from `.cache/` without running the extension, so state collected across pages is wrong on any rebuild.
- Changing an extension's configuration invalidates the whole cache; changing a file the configuration points to does not.
- `zensical build --strict` ignores warnings logged by an extension: it reports "No issues found" and exits 0.
- Adding any `markdown_extensions` table replaces Zensical's default extension set.

## Decision

1. **A Python-Markdown extension**, `zensical_pandoc_citations`, configured in `zensical.toml`.
2. **One bibliography per page**, listing what that page cites; nothing is collected across pages.
3. **Pandoc's citeproc renders everything**, from a BibTeX/BibLaTeX file tracked in the documented project's repository.
   The pandoc binary comes from the `pypandoc-binary` wheel, so `pip install` is the whole install; a `pandoc` key points at another binary.
4. **One pandoc call per citing page.**
   The page's citation groups are written, in document order, one per paragraph into a stub document, so numeric styles number in order and author-date styles disambiguate across the page.
   Each output paragraph is mapped back to its group's placeholder, which is stashed as raw HTML.
5. **Pandoc's syntax**: `[@key]`, `[see @a, p. 3; @b]`, `[-@key]`.
   Citations in fenced code at any indent, inline code, and inline or display maths are skipped.
6. **`<!-- bibliography -->` places the bibliography**; without it, the bibliography is appended to the page, as pandoc does.
   An HTML comment is invisible wherever the extension is not running.
7. **The style is a `.csl` file path** tracked in the repository; unset means pandoc's built-in `chicago-author-date`.
   Nothing is fetched at build time.
8. **Unknown keys are checked before pandoc runs**, by a regex scan of the `.bib`, and logged as a warning, or raised as `CitationError` with `strict = true`, since Zensical's `--strict` does not see the warning.
9. **Cache invalidation is documented, not handled**: after editing the `.bib` or `.csl`, run `zensical build --clean`.
   CI builds start without a cache, so deployed sites are always current.

## Reasons

Pandoc reads the `.bib` itself, so the package contains no BibTeX parser and no mapping from BibTeX fields to CSL.
On the same entries it was the only engine tested with no visible defects:

| | pandoc | hayagriva CLI | citeproc-py |
|---|---|---|---|
| HTML output | Yes, with `id="ref-<key>"` anchors and linked DOIs and URLs | No: plain text or ANSI | Yes, but URLs and DOIs unlinked |
| LaTeX in fields (`\emph`, maths) | Converted | Printed literally | Its BibTeX reader crashes on `\emph` |
| BibLaTeX `date`, `journaltitle`, `@online` | Handled | Handled | Dropped, or crashes on `@online` |
| Disambiguation | Yes | Yes, with stray punctuation (`(2020a,)`) | No |
| Unknown key | Warns on stderr, renders `key?` | Silently dropped, exit 0 | Callback |
| Python | Subprocess, bundled binary | Subprocess, Rust binary to install | In-process |

A citing page takes about 100 ms to render, against 3 ms for one without citations.
The bundled binary adds about 35 MB to an install on Linux.

## Consequences

- No site-wide bibliography, and no per-page configuration from front matter, until Zensical's module API exists.
  The scanning and rendering are plain functions, so moving them into a module should be a re-wrap rather than a rewrite.
- Bare citations without brackets (`@key says`) are not recognised, because outside brackets they cannot be told apart from email addresses and handles cheaply.
- Indented (unfenced) code blocks are not skipped, because they cannot be told apart from indented admonition and list content without parsing.
- Note styles such as `chicago-notes` produce footnotes, which the one-paragraph-per-group mapping does not handle.
- Title capitalisation is the `.bib` file's responsibility: styles that sentence-case titles need proper nouns brace-protected (`{Langevin}`).

## Rejected

- **hayagriva** (typst's citation engine): the command-line tool has no HTML output, prints LaTeX markup literally, and silently drops unknown keys; there is no Python binding, so using its library would mean maintaining a compiled extension.
- **citeproc-py**: no disambiguation, style bugs (`chicago-author-date` initialises given names), and a BibTeX reader that needs replacing with `bibtexparser`, `pylatexenc` and a hand-written mapping to CSL-JSON.
- **Querying papis at build time**: ties the build to one machine's library; a `.bib` exported from papis and committed works anywhere, including CI.
- **A site-wide bibliography from state shared across pages**: wrong whenever Zensical serves a page from its cache.
- **A `bib_hash` configuration key** to invalidate the cache: moving parts to keep a local preview fresh, when CI is unaffected and the module API should fix it properly.
