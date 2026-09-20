# -*- coding: utf-8 -*-
"""md2typst — convertisseur Markdown -> Typst (et PDF)."""

from .core import MarkdownToTypstConverter, convert_file

__version__ = "1.0.0"
__all__ = ["MarkdownToTypstConverter", "convert_file", "__version__"]
