# zensical-refs

Pandoc-rendered citations and per-page bibliographies for [Zensical](https://zensical.org/).

This page is built with it.
Citations are formatted by pandoc's citeproc [@Pandoc] from a `.bib` file, in any style written in the Citation Style Language [@CSL].

## Installation

```sh
pip install zensical-refs
```

Pandoc comes with the package, bundled by `pypandoc-binary`.

## Configuration

```toml
# zensical.toml
[project.markdown_extensions.zensical_refs]
bibliography = "refs.bib"
csl = "apa.csl"
strict = false
pandoc = ""
```

| Key | Default | Meaning |
| --- | --- | --- |
| `bibliography` | `refs.bib` | BibTeX/BibLaTeX file, relative to where `zensical` runs |
| `csl` | empty | CSL style file; empty for pandoc's built-in `chicago-author-date` |
| `strict` | `false` | Fail the build on a key missing from the bibliography, instead of warning |
| `pandoc` | empty | pandoc binary to use; empty for the bundled one |

Adding any `markdown_extensions` table replaces Zensical's default set, so list the other extensions you use alongside it.

Zensical's own `--strict` does not see warnings from Markdown extensions, so `strict = true` is the way to fail a build on a missing key.

## Writing citations

The syntax is pandoc's.

| Source | Renders as |
| --- | --- |
| `[@Pandoc]` | [@Pandoc] |
| `[@Pandoc; @CSL]` | [@Pandoc; @CSL] |
| `[see @CSL, sec. 2]` | [see @CSL, sec. 2] |
| `MacFarlane [-@Pandoc]` | MacFarlane [-@Pandoc] |

The bibliography goes where the page has `<!-- bibliography -->` on a line of its own, as on this page, or at the end of the page if it has none.
It lists only what the page cites.

Citations inside code blocks, inline code and maths are left as written, as `` `[@Pandoc]` `` shows.

Bare citations without brackets (`@Pandoc says`) are not recognised.

## Rebuilding

Zensical caches rendered pages and does not notice edits to the `.bib` or `.csl` file.
After changing either, run `zensical build --clean`.

## References

<!-- bibliography -->
