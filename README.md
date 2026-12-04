# zensical-pandoc-citations

[![PyPI version](https://img.shields.io/pypi/v/zensical-pandoc-citations)](https://pypi.org/project/zensical-pandoc-citations/)
[![Python versions](https://img.shields.io/pypi/pyversions/zensical-pandoc-citations)](https://pypi.org/project/zensical-pandoc-citations/)
[![CI](https://github.com/jmarshrossney/zensical-pandoc-citations/actions/workflows/ci.yml/badge.svg)](https://github.com/jmarshrossney/zensical-pandoc-citations/actions/workflows/ci.yml)
[![Docs](https://github.com/jmarshrossney/zensical-pandoc-citations/actions/workflows/docs.yml/badge.svg)](https://jmarshrossney.github.io/zensical-pandoc-citations)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/jmarshrossney/zensical-pandoc-citations/blob/main/LICENSE)

Render citations and bibliographies in [Zensical](https://zensical.org/) sites.

References are specified in a `.bib` file, formatted by pandoc's citeproc, and styled using a `.csl` file written in the Citation Style Language.

See the [**documentation**](https://jmarshrossney.github.io/zensical-pandoc-citations/) for both instructions and an example of how this looks in practice.

> [!NOTE]
> This is a stop-gap solution, up until the [Zensical module API](https://zensical.org/roadmap/#module-api) system is released.
> When that happens, I'd expect to see a better implementation appear fairly quickly.

## Installation

```sh
uv add zensical-pandoc-citations
# or
pip install zensical-pandoc-citations
```

This also installs pandoc through [`pypandoc-binary`](https://pypi.org/project/pypandoc-binary/).

## Configuration

```toml
# zensical.toml
[project.markdown_extensions.zensical_pandoc_citations]
bibliography = "refs.bib"
csl = "apa.csl"
strict = false
pandoc = ""
css = "default"
tooltips = true
```

| Key | Default | Meaning |
| --- | --- | --- |
| `bibliography` | `refs.bib` | BibTeX/BibLaTeX file, relative to where `zensical` runs |
| `csl` | empty | CSL style file; empty for pandoc's built-in `chicago-author-date` |
| `strict` | `false` | Fail the build on a key missing from the bibliography, instead of warning |
| `pandoc` | empty | pandoc binary to use; empty for the bundled one |
| `css` | `"default"` | Bundled stylesheet for the bibliography, or `"none"` |
| `tooltips` | `true` | Show each cited entry in a tooltip over the citation |


## Writing citations

The syntax is inherited from pandoc.

| Source | Renders as |
| --- | --- |
| `[@Metropolis1953]` | (Metropolis et al. 1953) |
| `[@Metropolis1953; @Harris2020]` | (Metropolis et al. 1953; Harris et al. 2020) |
| `[see @Harris2020, p. 358]` | (see Harris et al. 2020, 358) |
| `Metropolis et al. [-@Metropolis1953]` | Metropolis et al. (1953) |


## Customisation 

### Placement

By default the bibliography is placed at the end of the page.
If the page has `<!-- bibliography -->` (on a line of its own) it will instead be placed there.

### CSS

You can override the bundled CSS rules in [default.css](https://github.com/jmarshrossney/zensical-pandoc-citations/blob/main/src/zensical_pandoc_citations/css/default.css) in your own stylesheet (no need for `!important`), e.g.

```css
/* docs/stylesheets/extra.css */
.csl-bib-body {
  font-size: inherit;
}
.csl-bib-body .csl-entry {
  margin-bottom: 0.4em;
}
```

```toml
# zensical.toml
[project]
extra_css = ["stylesheets/extra.css"]
```

## Troubleshooting

- Citations inside code blocks, inline code and maths are left as written.
- Bare citations without brackets (`@Metropolis1953 says`) are not recognised.
- Zensical caches rendered pages and does not notice edits to the `.bib` or `.csl` file.
  After changing either, run `zensical build --clean`.
- The hover behaviour reuses Zensical's footnote tooltips, so it requires that theme feature to be turned on:
  ```toml
  [project.theme]
  features = ["content.footnote.tooltips"]
  ```

