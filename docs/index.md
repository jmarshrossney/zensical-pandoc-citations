# zensical-pandoc-citations

Render citations and bibliographies in [Zensical](https://zensical.org/) sites (such as this one).

References are specified in a `.bib` file, formatted by pandoc's citeproc [@Pandoc], and styled using a `.csl` file written in the Citation Style Language [@CSL].

!!! note
    This is a stop-gap solution, up until the [Zensical module API](https://zensical.org/roadmap/#module-api) system is released.
    When that happens, I'd expect to see a better implementation appear fairly quickly.

## Installation

Install from the github repository.

=== "uv"

    ```sh
    uv add git+https://github.com/jmarshrossney/zensical-pandoc-citations
    ```

=== "pip"

    ```sh
    pip install git+https://github.com/jmarshrossney/zensical-pandoc-citations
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
| `[@Metropolis1953]` | [@Metropolis1953] |
| `[@Metropolis1953; @Harris2020]` | [@Metropolis1953; @Harris2020] |
| `[see @Harris2020, p. 358]` | [see @Harris2020, p. 358] |
| `Metropolis et al. [-@Metropolis1953]` | Metropolis et al. [-@Metropolis1953] |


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

- Citations inside code blocks, inline code and maths are left as written, as `` `[@Metropolis1953]` `` shows.
- Bare citations without brackets (`@Metropolis1953 says`) are not recognised.
- Zensical caches rendered pages and does not notice edits to the `.bib` or `.csl` file.
  After changing either, run `zensical build --clean`.
- The hover behaviour reuses Zensical's footnote tooltips, so it requires that theme feature to be turned on:
  ```toml
  [project.theme]
  features = ["content.footnote.tooltips"]
  ```

## References

<!-- bibliography -->
