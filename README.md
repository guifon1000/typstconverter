
# md2typst — Markdown -> Typst (and PDF)

A **standalone** converter (stdlib only) that produces typst documents
that **compile**: no surprises at `typst compile` time.

```
md2typst document.md            # -> document.typ
md2typst document.md --pdf      # -> document.pdf
```

## What it does well

- **Markdown tables -> real `#table(...)`** with `table.header`
  (the old ecosystem mangled them into comments).
- **Robust typst escaping**: body text is escaped
  (`\#`, `\$`, `\@`, `\[`, `\]`, backslash, unpaired `*` and `_`)
  while inline code, math ($..$) and generated constructs
  (#image, #link, bold, italic) are **protected**.
- **Single-pass emphasis**: `**bold**` becomes `*bold*` (italic does not
  swallow it), `*italic*` -> `_italic_`, `~~strikethrough~~` ->
  `#strike[..]`.
- **Common LaTeX math -> typst math**: `\frac`, `\sqrt`, `\pi`,
  Greek letters, operators, `\text{..}`.
- **Setext headings** (`Title` followed by `===` / `---`), lists, block
  quotes (`#quote`), horizontal rules, links (`#link`), images (`#image`).
- **Fonts with fallback**: `("Linux Libertine", "New Computer Modern")`,
  `lang: "fr"`, justified paragraphs — the standard header can be
  disabled (`--no-header`).

## Requirements

- Python >= 3.10 (stdlib only).
- `typst` on the PATH, **only** for `--pdf`
  (https://typst.app / `winget install typst`).

## Installation

```
cd C:/Users/guill/typstconverter
pip install -e .
```

Two equivalent commands: `md2typst` and `typstconverter`.

## Honest limitations

- images: http URLs are not supported by typst (local paths only);
- no complex LaTeX math (matrices, environments);
- code block contents are passed through verbatim (bare fence, language
  dropped: tag the block in typst if you want syntax highlighting);
- HTML in markdown is ignored.

## Tests

```
pip install -e . && python -m pytest tests/ -q
```
