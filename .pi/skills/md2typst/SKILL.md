---
name: md2typst
description: Standalone Markdown -> Typst (and PDF) converter — real tables, robust typst escaping, common LaTeX math. Use whenever a .md file needs to be turned into a .typ or .pdf.
---

# md2typst — Markdown -> Typst / PDF

Standalone tool: `C:/Users/guill/typstconverter` (stdlib only,
`md2typst` command, `typstconverter` package). PDF requirement: `typst`
on the PATH.

## Commands

```
md2typst doc.md                 # -> doc.typ
md2typst doc.md --pdf           # -> doc.pdf (typst compile)
md2typst doc.md -o out.typ --no-header
```

## What the tool guarantees

- **The output COMPILES**: body text is escaped (`\#`, `\$`,
  `\@`, `\[`, `\]`, backslash, unpaired `*` and `_`) while inline
  code, math and generated constructs are protected.
- **Markdown tables -> real `#table(...)`** with `table.header` —
  no tables mangled into comments.
- **Reliable emphasis**: `**bold**` -> `*bold*`, `*italic*` ->
  `_italic_` (single regex pass: italic does not swallow bold),
  `~~strikethrough~~` -> `#strike[..]`.
- **Common LaTeX math**: `\frac`, `\sqrt`, Greek letters, operators,
  `\text{..}` -> typst math.
- Standard header: fonts with fallback ("Linux Libertine",
  "New Computer Modern"), `lang: "fr"`, justified paragraphs;
  `--no-header` to remove it (for embedding into an existing document).

## Known pitfalls

- images: LOCAL paths only (http URLs do not compile in typst);
- complex LaTeX math (matrices, environments) is not converted;
- links: the link TEXT is inserted as-is into the typst content —
  if it contains typst special characters, they must be escaped
  by hand;
- code blocks: verbatim content, bare fence (no per-language
  highlighting — add ```lang in the .typ if needed).

## Troubleshooting

- `typst` not found: install it (`winget install --id Typst.Typst`)
  — only needed for `--pdf`.
- missing font: the header uses a fallback LIST, do not replace it
  with a single font.
- a buggy case: reproduce it as a test in
  `C:/Users/guill/typstconverter/tests/` then fix the parser.
