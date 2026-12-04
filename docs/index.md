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
css = "default"
tooltips = true
```

| Key | Default | Meaning |
| --- | --- | --- |
| `bibliography` | `refs.bib` | BibTeX/BibLaTeX file, relative to where `zensical` runs |
| `csl` | empty | CSL style file; empty for pandoc's built-in `chicago-author-date` |
| `strict` | `false` | Fail the build on a key missing from the bibliography, instead of warning |
| `pandoc` | empty | pandoc binary to use; empty for the bundled one |
| `css` | `"default"` | Bundled stylesheet for the bibliography, or `"none"`; see [Styling the bibliography](#styling-the-bibliography) |
| `tooltips` | `true` | Show each cited entry in a tooltip over the citation; see [Tooltips](#tooltips) |

Adding any `markdown_extensions` table replaces Zensical's default set, so list the other extensions you use alongside it.

Zensical's own `--strict` does not see warnings from Markdown extensions, so `strict = true` is the way to fail a build on a missing key.

## Styling the bibliography

The `css` key names a stylesheet bundled with the package, which goes in a `<style>` element before each page's bibliography.
`"default"`, the only one so far, sets the entries in a slightly smaller font with space between them, gives author-date styles a hanging indent, and puts a numeric style's labels in a column of their own.
`"none"` leaves it out.

Every bundled rule has zero specificity, so your own stylesheet overrides any of it without `!important`:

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

pandoc marks up the bibliography as a `div.csl-bib-body`, with the class `hanging-indent` when the CSL style asks for one, holding a `div.csl-entry` for each entry.
In numeric styles each entry holds a `div.csl-left-margin` for the label and a `div.csl-right-inline` for the rest.
With tooltips on, each entry's contents are wrapped in one more `div.csl-entry-body`.

## Tooltips

Hovering over a citation shows the full bibliography entry, as on this page.
This reuses Zensical's footnote tooltips, so it needs that theme feature turned on:

```toml
[project.theme]
features = ["content.footnote.tooltips"]
```

Without it, citations are plain links to the bibliography.
The extension marks citation links with the class the theme looks for, `footnote-ref`, which is not a documented interface: a Zensical release could change it.
A small stylesheet that keeps citations from looking like footnote markers comes with the tooltips, whatever `css` is set to.

## Writing citations

The syntax is pandoc's.

| Source | Renders as |
| --- | --- |
| `[@Metropolis1953]` | [@Metropolis1953] |
| `[@Metropolis1953; @Harris2020]` | [@Metropolis1953; @Harris2020] |
| `[see @Harris2020, p. 358]` | [see @Harris2020, p. 358] |
| `Metropolis et al. [-@Metropolis1953]` | Metropolis et al. [-@Metropolis1953] |

The bibliography goes where the page has `<!-- bibliography -->` on a line of its own, as on this page, or at the end of the page if it has none.
It lists only what the page cites.

Citations inside code blocks, inline code and maths are left as written, as `` `[@Metropolis1953]` `` shows.

Bare citations without brackets (`@Metropolis1953 says`) are not recognised.

## Rebuilding

Zensical caches rendered pages and does not notice edits to the `.bib` or `.csl` file.
After changing either, run `zensical build --clean`.

## References

<!-- bibliography -->
