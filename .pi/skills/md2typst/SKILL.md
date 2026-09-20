---
name: md2typst
description: Convertisseur Markdown -> Typst (et PDF) standalone — tableaux réels, échappement typst robuste, maths LaTeX courantes. À utiliser dès qu'on veut transformer un .md en .typ ou .pdf.
---

# md2typst — Markdown -> Typst / PDF

Outil standalone : `C:/Users/guill/typstconverter` (stdlib uniquement,
commande `md2typst`, package `typstconverter`). Prérequis PDF : `typst`
dans le PATH.

## Commandes

```
md2typst doc.md                 # -> doc.typ
md2typst doc.md --pdf           # -> doc.pdf (typst compile)
md2typst doc.md -o out.typ --no-header
```

## Ce que l'outil garantit

- **Le résultat COMPILE** : le texte courant est échappé (`\#`, `\$`,
  `\@`, `\[`, `\]`, backslash, `*` et `_` non appariés) pendant que
  code inline, maths et constructions générées sont protégés.
- **Tableaux markdown -> vrais `#table(...)`** avec `table.header` —
  pas de tableaux détruits en commentaires.
- **Emphases fiables** : `**gras**` -> `*gras*`, `*italique*` ->
  `_italique_` (une passe regex : l'italique ne dévore pas le gras),
  `~~barré~~` -> `#strike[..]`.
- **Maths LaTeX courantes** : `\frac`, `\sqrt`, grecs, opérateurs,
  `\text{..}` -> math typst.
- En-tête standard : polices avec repli ("Linux Libertine",
  "New Computer Modern"), `lang: "fr"`, paragraphe justifié ;
  `--no-header` pour l'enlever (à intégrer dans un document existant).

## Pièges connus

- images : chemins LOCAUX only (les URL http ne compilent pas en typst) ;
- maths LaTeX complexes (matrices, environnements) non converties ;
- liens : le TEXTE du lien est inséré tel quel dans le contenu typst —
  s'il contient des caractères spéciaux typst, il faut les échapper à
  la main ;
- blocs de code : contenu verbatim, clôture nue (pas de coloration par
  langage — ajouter ```lang dans le .typ si voulu).

## Dépannage

- `typst` introuvable : l'installer (`winget install --id Typst.Typst`)
  — uniquement nécessaire pour `--pdf`.
- police absente : l'en-tête utilise une LISTE avec repli, ne pas la
  remplacer par une police seule.
- un cas qui bugge : le reproduire en test dans
  `C:/Users/guill/typstconverter/tests/` puis corriger le parseur.
