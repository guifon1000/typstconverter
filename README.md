# md2typst — Markdown -> Typst (et PDF)

Convertisseur **standalone** (stdlib uniquement) qui produit des
documents typst qui **compilent** : pas de surprise au `typst compile`.

```
md2typst document.md            # -> document.typ
md2typst document.md --pdf      # -> document.pdf
```

## Ce qu'il fait bien

- **Tableaux markdown -> vrais `#table(...)`** avec `table.header`
  (l'ancien écosystème les détruisait en commentaires).
- **Échappement typst robuste** : le texte courant est échappé
  (`\#`, `\$`, `\@`, `\[`, `\]`, backslash, `*` et `_` non appariés)
  pendant que code inline, maths ($..$) et constructions générées
  (#image, #link, gras, italique) sont **protégés**.
- **Emphases en une passe** : `**gras**` reste `*gras*` (l'italique ne
  le dévore pas), `*italique*` -> `_italique_`, `~~barré~~` ->
  `#strike[..]`.
- **Maths LaTeX courantes -> math typst** : `\frac`, `\sqrt`, `\pi`,
  grecs, opérateurs, `\text{..}`.
- **Titres Setext** (`Titre` suivi de `===` / `---`), listes, citations
  (`#quote`), lignes horizontales, liens (`#link`), images (`#image`).
- **Polices avec repli** : `("Linux Libertine", "New Computer Modern")`,
  `lang: "fr"`, paragraphe justifié — en-tête standard désactivable
  (`--no-header`).

## Prérequis

- Python >= 3.10 (stdlib uniquement).
- `typst` dans le PATH **uniquement** pour `--pdf`
  (https://typst.app / `winget install typst`).

## Installation

```
cd C:/Users/guill/typstconverter
pip install -e .
```

Deux commandes équivalentes : `md2typst` et `typstconverter`.

## Limites honnêtes

- images : URL http non supportées par typst (chemins locaux only) ;
- pas de maths LaTeX complexes (matrices, environnements) ;
- le contenu des blocs de code est passé verbatim (lang conservé via
  la clôture nue : typer le bloc dans typst si coloration voulue) ;
- html markdown ignoré.

## Tests

```
pip install -e . && python -m pytest tests/ -q
```
