#!/usr/bin/env python3
"""Convertisseur Markdown -> Typst.

Conçu pour produire des documents typst qui COMPILENT :
- tableaux markdown -> vrais #table(...) (avec en-tête) ;
- échappement typst robuste du texte courant (#, $, @, [, ], backslash)
  en protégeant code inline, math et constructions générées ;
- polices avec repli ("Linux Libertine", "New Computer Modern") ;
- option --pdf : compile le .typ via `typst`.

Usage :
  md2typst doc.md                 # -> doc.typ
  md2typst doc.md --pdf           # -> doc.pdf
  python -m typstconverter doc.md --pdf
"""

import re
import subprocess
import sys
import argparse
from pathlib import Path

_BS = chr(92)          # backslash, écrit sans backslash littéral
_NULL = chr(0)         # marqueur interne de protection


class MarkdownToTypstConverter:
    """Convertit du Markdown en Typst."""

    def __init__(self):
        self.in_code_block = False
        self.in_display_math = False
        self.math_buffer = []

    # ------------------------------------------------------------ pipeline
    def convert(self, markdown_text: str) -> str:
        self.in_code_block = False
        self.in_display_math = False
        self.math_buffer = []
        lines = markdown_text.split("\n")
        out = []
        i = 0
        n = len(lines)
        while i < n:
            line = lines[i]

            # --- blocs de maths display $$...$$ ou \[...\]
            if self.in_display_math and line.strip() in ("$$", _BS + "]"):
                self.in_display_math = False
                out.append("$ " + self._convert_latex_math(
                    "\n".join(self.math_buffer)) + " $")
                self.math_buffer = []
                i += 1
                continue
            if line.strip() in ("$$", _BS + "["):
                self.in_display_math = True
                self.math_buffer = []
                i += 1
                continue
            if self.in_display_math:
                self.math_buffer.append(line.strip())
                i += 1
                continue

            # --- blocs de code clôturés
            if line.strip().startswith("```"):
                self.in_code_block = not self.in_code_block
                out.append("```")
                i += 1
                continue
            if self.in_code_block:
                out.append(line)
                i += 1
                continue

            # --- titres Setext (Titre suivi de === ou ---)
            if i + 1 < n and line.strip() and \
                    re.match(r"^=+\s*$", lines[i + 1]):
                out.append("= " + self._convert_inline(line.strip()))
                i += 2
                continue
            if i + 1 < n and line.strip() and \
                    re.match(r"^-+\s*$", lines[i + 1]) and \
                    not line.strip().startswith(("-", "*", "+", ">")):
                out.append("== " + self._convert_inline(line.strip()))
                i += 2
                continue

            # --- tableaux : bufferiser les lignes de cellules
            if line.strip().startswith("|"):
                bloc = []
                while i < n and lines[i].strip().startswith("|"):
                    bloc.append(lines[i])
                    i += 1
                out.append(self._convert_table(bloc))
                continue

            out.append(self._convert_line(line))
            i += 1
        return "\n".join(out)

    # ---------------------------------------------------------------- maths
    def _convert_latex_math(self, math_text: str) -> str:
        """Conversions LaTeX -> math typst (les plus courantes)."""
        def frac(m):
            return "((" + m.group(1).strip() + ")/(" + \
                m.group(2).strip() + "))"

        precedent = None
        while precedent != math_text:
            precedent = math_text
            math_text = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", frac,
                               math_text)
        remplacements = {
            "\\cdot": " dot ", "\\times": " times ",
            "\\left": "", "\\right": "",
            "\\infty": "infinity", "\\pm": "plus.minus",
            "\\geq": ">=", "\\ge": ">=", "\\leq": "<=", "\\le": "<=",
            "\\neq": "!=", "\\ne": "!=",
            "\\sum": "sum", "\\prod": "product", "\\int": "integral",
            "\\alpha": "alpha", "\\beta": "beta", "\\gamma": "gamma",
            "\\delta": "delta", "\\theta": "theta", "\\pi": "pi",
            "\\rho": "rho", "\\sigma": "sigma", "\\omega": "omega",
        }
        for latex, typst in remplacements.items():
            math_text = math_text.replace(latex, typst)
        math_text = re.sub(r"\\text\{([^}]*)\}", r'"\1"', math_text)
        math_text = re.sub(r"\\sqrt\{([^{}]*)\}",
                           lambda m: "sqrt(" + m.group(1) + ")", math_text)
        for func in ("sin", "cos", "tan", "log", "ln", "exp", "max", "min",
                     "arcsin", "arccos", "arctan"):
            math_text = math_text.replace("\\" + func, func)
        return math_text

    # ---------------------------------------------------------------- ligne
    def _convert_line(self, line: str) -> str:
        if not line.strip():
            return line
        m = re.match(r"^(#{1,6})\s+(.+)$", line)
        if m:
            return "=" * len(m.group(1)) + " " + \
                self._convert_inline(m.group(2))
        if re.match(r"^(\*\*\*+|\s*---+\s*|___+)\s*$", line):
            return "#line(length: 100%)"
        if line.strip().startswith(">"):
            contenu = self._convert_inline(re.sub(r"^>\s?", "", line))
            return "#quote(block: true)[" + contenu + "]"
        m = re.match(r"^(\s*)([-*+])\s+(.+)$", line)
        if m:
            return " " * len(m.group(1)) + "- " + \
                self._convert_inline(m.group(3))
        m = re.match(r"^(\s*)(\d+)[.)]\s+(.+)$", line)
        if m:
            return " " * len(m.group(1)) + "+ " + \
                self._convert_inline(m.group(3))
        return self._convert_inline(line)

    # --------------------------------------------------------------- inline
    def _convert_inline(self, text: str) -> str:
        """Conversions inline, puis échappement typst du texte courant.

        Le code inline (backticks), les maths ($..$) et les constructions
        générées (#image, #link, gras, italique...) sont PROTÉGÉS de
        l'échappement."""
        protege = []

        def _protege(x):
            protege.append(x.group(0) if hasattr(x, "group") else x)
            return _NULL + str(len(protege) - 1) + _NULL

        def _echappe(m):
            return _protege("$" + self._convert_latex_math(m.group(1)) +
                            "$")

        # 1. code inline : contenu verbatim (typst raw)
        text = re.sub(r"`[^`]+`", _protege, text)
        # 2. maths inline : converties puis protégées
        #    Heuristique pandoc : l'ouverture $ n'est PAS suivie d'espace
        #    et la fermeture $ n'est PAS précédée d'espace — sinon ce
        #    sont des dollars monétaires (210 $/h ... 550 $/jour).
        text = re.sub(r"\$([^\s$](?:[^$]*?[^\s$])?)\$", _echappe, text)

        # 3. constructions typst générées — UNE passe unique pour les
        #    emphases (sinon l'italique dévorait le gras)
        text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)",
                      lambda m: '#image("' + m.group(2) + '")', text)
        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                      lambda m: '#link("' + m.group(2) + '")[' +
                                m.group(1) + ']', text)

        def _emphase(m):
            if m.group(1) is not None:
                return "*" + m.group(1) + "*"       # **gras**
            if m.group(2) is not None:
                return "*" + m.group(2) + "*"       # __gras__
            if m.group(3) is not None:
                return "_" + m.group(3) + "_"       # *italique*
            if m.group(4) is not None:
                return "_" + m.group(4) + "_"       # _italique_
            return "#strike[" + m.group(5) + "]"    # ~~barré~~

        text = re.sub(
            r"\*\*(.+?)\*\*|__(.+?)__"
            r"|(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)"
            r"|(?<!_)_(?!_)(.+?)(?<!_)_(?!_)"
            r"|~~(.+?)~~",
            _emphase, text)

        # 4. protéger TOUT ce qui a été généré (et le code/maths déjà
        #    protégés) avant l'échappement
        motif_genere = re.compile(
            "#image\\(\"[^\"]*\"\\)"                     # image
            "|#link\\(\"[^\"]*\"\\)\\[[^\\]]*\\]"        # lien
            "|#strike\\[[^\\]]*\\]"                      # barré
            "|\\*[^*" + _NULL + "]+\\*"                  # gras
            "|_[^_" + _NULL + "]+_")                     # italique
        text = motif_genere.sub(_protege, text)

        # 5. échappement typst du texte RESTANT
        text = text.replace(_BS, _BS + _BS)
        for car in ("#", "$", "@", "[", "]"):
            text = text.replace(car, _BS + car)
        text = text.replace("*", _BS + "*").replace("_", _BS + "_")

        # 6. restauration des zones protégées
        def _restaure(m):
            return protege[int(m.group(1))]

        return re.sub(_NULL + r"(\d+)" + _NULL, _restaure, text)

    # -------------------------------------------------------------- tableaux
    def _convert_table(self, lignes):
        """Buffer de lignes markdown -> un seul bloc #table(...)."""
        rangees = []
        for ligne in lignes:
            cellules = [c.strip()
                        for c in ligne.strip().strip("|").split("|")]
            if all(re.match(r"^:?-+:?$", c) for c in cellules if c):
                continue                       # ligne de séparation
            rangees.append(cellules)
        if not rangees:
            return ""
        ncol = max(len(r) for r in rangees)
        for r in rangees:
            r.extend([""] * (ncol - len(r)))
        colonnes = ", ".join(["1fr"] * ncol)
        en_tete = ", ".join("[" + self._convert_inline(c) + "]"
                            for c in rangees[0])
        corps = ",\n".join(
            ", ".join("[" + self._convert_inline(c) + "]" for c in r)
            for r in rangees[1:])
        return ("#table(\n  columns: (" + colonnes + "),\n"
                "  table.header(" + en_tete + "),\n  " + corps +
                ",\n)")


def _entete_typst() -> str:
    return ('#set document(title: "Document")\n'
            '#set page(paper: "a4", margin: (x: 1.5cm, y: 2cm), '
            'numbering: "1")\n'
            '#set text(font: ("Linux Libertine", "New Computer Modern"), '
            'size: 11pt, lang: "fr")\n'
            '#set par(justify: true)\n\n')


def convert_file(input_path, output_path=None, add_header=True,
                 pdf=False):
    """Convertit un fichier markdown ; renvoie le chemin .typ (ou .pdf).

    pdf=True : compile le .typ via `typst` et renvoie le chemin du PDF.
    """
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            markdown = f.read()
    except FileNotFoundError:
        print(f"Erreur : fichier introuvable : {input_path}",
              file=sys.stderr)
        sys.exit(1)

    typst_content = MarkdownToTypstConverter().convert(markdown)
    if add_header:
        typst_content = _entete_typst() + typst_content

    if output_path is None:
        output_path = Path(input_path).with_suffix(".typ")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(typst_content)
    print(f"Convertis : {input_path} -> {output_path}")

    if pdf:
        resultat = subprocess.run(
            ["typst", "compile", str(output_path)],
            capture_output=True, text=True)
        if resultat.returncode != 0:
            print(f"Erreur typst :\n{resultat.stderr}", file=sys.stderr)
            sys.exit(1)
        pdf_path = Path(output_path).with_suffix(".pdf")
        print(f"PDF : {pdf_path}")
        return pdf_path
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Convertit un fichier Markdown en Typst (et PDF)")
    parser.add_argument("input", type=Path, help="Fichier Markdown")
    parser.add_argument("-o", "--output", type=Path,
                        help="Sortie .typ (défaut : même nom)")
    parser.add_argument("--no-header", action="store_true",
                        help="Pas d'en-tête typst standard")
    parser.add_argument("--pdf", action="store_true",
                        help="Compile aussi le PDF via typst")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Erreur : fichier introuvable : {args.input}",
              file=sys.stderr)
        sys.exit(1)

    convert_file(args.input, args.output,
                 add_header=not args.no_header, pdf=args.pdf)


if __name__ == "__main__":
    main()
