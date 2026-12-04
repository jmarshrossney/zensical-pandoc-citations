# AGENTS.md

`zensical-pandoc-citations` — Pandoc-rendered citations and per-page bibliographies for Zensical.

Run every check with `uv run just`; `uv run just --list` shows the other recipes.
[CONTRIBUTING.md](CONTRIBUTING.md) explains the setup and the recipes, and how to release.
Project-specific recipes go in `zensical-pandoc-citations.just`, which the justfile imports and the template never writes.
Other tools add their own workflow file under `.github/workflows/` rather than jobs in `ci.yml`.
Releases are made by the maintainer only.
`README.md` and `docs/index.md` cover the same ground, so a change to one should be reflected in the other; the README differs only where GitHub cannot render something, such as citations and admonitions.

## Gotchas

- Zensical has no plugin API yet, so this is a Python-Markdown extension; see [ADR 0001](docs/adr/0001-pandoc-citations-as-a-markdown-extension.md) before changing the design.
- `zensical build --strict` ignores warnings an extension logs, so an unknown key only fails a build with the extension's own `strict = true`.
- Any `markdown_extensions` table in `zensical.toml` replaces Zensical's default extension set.
- Zensical serves unchanged pages from `.cache/` without running the extension; a test or a manual check that edits the `.bib` needs `zensical build --clean`.
- Python-Markdown only unwraps stashed block HTML from an exact `<p>placeholder</p>`, so a trailing blank line after the bibliography placeholder leaves it wrapped in `<p>`.
- `tests/test_zensical.py` builds a real site; bugs with indented fences and maths only showed up there, so check a parsing change against it, not just the unit tests.

<!--
Generated once from the template recorded in .copier-answers.yml.
`copier update` never touches this file, so it is the project's to rewrite.
-->
- Citation tooltips borrow the theme's footnote tooltips by adding `class="footnote-ref"` to pandoc's links; `test_theme_still_has_footnote_tooltips` fails when a Zensical release changes what that script looks for.
