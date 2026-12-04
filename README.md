# zensical-refs

Pandoc-rendered citations and per-page bibliographies for [Zensical](https://zensical.org/).

A stopgap: a Python-Markdown extension, because Zensical has no public plugin API yet.
Write `[@key]` in a page, keep a `.bib` file in the repository, and each page gets its citations and its own bibliography, formatted by pandoc's citeproc in any [CSL style](https://github.com/citation-style-language/styles).
Pandoc comes with the package, bundled by `pypandoc-binary`, so nothing else needs installing.

## Installation

```sh
pip install zensical-refs
```

## Usage

```toml
# zensical.toml
[project.markdown_extensions.zensical_refs]
bibliography = "refs.bib"  # relative to where zensical runs
csl = "apa.csl"            # optional; pandoc's chicago-author-date if unset
strict = false             # true: an unknown key fails the build
css = "default"            # bundled bibliography stylesheet, or "none"
tooltips = true            # entry in a tooltip; needs content.footnote.tooltips
```

Adding any `markdown_extensions` table replaces Zensical's default set, so list the other extensions you use alongside it.

```markdown
Calibration needs a discrepancy term [@Kennedy2001; see @Brynjarsdottir2014, sec. 3].
Kennedy and O'Hagan [-@Kennedy2001] showed this.

## References

<!-- bibliography -->
```

- Anything pandoc accepts inside brackets works: several keys, prefixes, locators, `-@key` to suppress the author.
- `<!-- bibliography -->` places the bibliography; without it, the bibliography is appended to the page.
- Citations inside code and maths are left alone.
- With the theme feature `content.footnote.tooltips`, hovering over a citation shows the full entry.

Restyle the bibliography with your own `extra_css`: the bundled rules have zero specificity, so yours win.

After editing the `.bib` or `.csl`, run `zensical build --clean`: Zensical's cache does not notice changes to them.

See the [documentation](https://jmarshrossney.github.io/zensical-refs) for more.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: `uv sync`, then `uv run just`.

```
uv run just                  # lint, typecheck, test, docs
uv run just lint             # ruff format, ruff check --fix
uv run just lint-check       # non-mutating variant, used by CI
uv run just typecheck        # pyright
uv run just test             # pytest
uv run just test-cov         # pytest with coverage, fails under 90%
uv run just doctest          # run the doctest examples in src/
uv run just docs             # zensical build
uv run just docs-serve       # the same, with a live-reloading local server
uv run just bump             # re-pin uv and the pre-commit hooks to the installed uv
```

---

Generated from a [Copier](https://copier.readthedocs.io/) template, recorded in
`.copier-answers.yml`. Pull later template changes with `copier update`.
