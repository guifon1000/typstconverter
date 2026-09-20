#!/usr/bin/env python3
"""CLI md2typst — convertit un fichier Markdown en Typst (et PDF)."""
import argparse
import sys
from pathlib import Path

from .core import convert_file


def main():
    parser = argparse.ArgumentParser(
        prog="md2typst",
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
        raise SystemExit(1)

    convert_file(args.input, args.output,
                 add_header=not args.no_header, pdf=args.pdf)


if __name__ == "__main__":
    main()
