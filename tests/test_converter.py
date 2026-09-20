"""Tests du convertisseur Markdown -> Typst (rincewind/utils)."""
import subprocess

import pytest

from typstconverter.core import MarkdownToTypstConverter, convert_file

TYPST_DISPONIBLE = subprocess.run(
    ["typst", "--version"], capture_output=True).returncode == 0


def conv(md):
    """Un convertisseur FRAIS par appel (pas d'état partagé)."""
    return MarkdownToTypstConverter().convert(md)


def test_titres_et_hr():
    md = "# Titre\n\n## Sous-titre\n\n---\n"
    out = conv(md).splitlines()
    assert out[0] == "= Titre"
    assert out[2] == "== Sous-titre"
    assert "#line(length: 100%)" in out


def test_setext_headings():
    assert conv("Mon titre\n=========").splitlines()[0] == "= Mon titre"
    assert conv("Sous-titre\n---------").startswith("== ")


def test_emphase_et_code():
    out = conv("du **gras** et de l'*italique* et du `code_verbatim`")
    assert "*gras*" in out            # le gras NE devient PAS italique
    assert "_italique_" in out
    assert "`code_verbatim`" in out


def test_echappement_typst():
    """#, $, @, [, ], * isolé : échappés pour que ça COMPILE."""
    out = conv("La face #3 coûte $5 et vise a@b.fr [OK]. 3 * 4 = 12.")
    assert "\\#3" in out
    assert "a\\@b.fr" in out
    assert "\\[OK\\]" in out
    assert "3 \\* 4" in out


def test_tableau_vrai_bloc_table():
    md = "| A | B |\n|---|---|\n| 1 | 2 |\n| 3 | 4 |"
    out = conv(md)
    assert "#table(" in out
    assert "table.header([A], [B])" in out
    assert "[1], [2]" in out
    assert "[3], [4]" in out
    assert out.count("[A]") == 1       # l'en-tête n'est pas dupliqué


def test_maths_inline_et_display():
    out = conv("aire $\\frac{a}{b}$ fin")
    assert "((a)/(b))" in out
    out2 = conv("$$\nx = \\frac{1}{2}\n$$")
    assert "((1)/(2))" in out2


def test_listes_et_citations():
    md = "- un\n- deux\n\n1. premier\n2. deux\n\n> citation"
    out = conv(md)
    assert "- un" in out
    assert "+ premier" in out
    assert "#quote(block: true)" in out


def test_code_bloque_inchange():
    md = "```python\nx = '#pas un titre'  # et $math$\n```"
    out = conv(md)
    assert "'#pas un titre'" in out    # le # du code n'est PAS échappé


def test_liens_et_images():
    out = conv("[doc](https://x.fr) ![alt](img.png)")
    assert '#link("https://x.fr")[doc]' in out
    assert '#image("img.png")' in out


def test_etat_reinitialise_entre_appels():
    """Un bloc de code non refermé ne pollue pas l'appel suivant."""
    conv("```python\nx = 1\n")            # fence non fermée
    out = conv("# Titre après")
    assert out.startswith("= Titre")


@pytest.mark.skipif(not TYPST_DISPONIBLE, reason="typst non disponible")
def test_le_reste_compile_avec_typst(tmp_path):
    """Le document converti COMPILE."""
    md = tmp_path / "t.md"
    md.write_text(
        "# Titre\n\nTexte avec #hashtag, a@b.fr et [crochets].\n\n"
        "| A | B |\n|---|---|\n| 1 | 2 |\n\n- item un\n- item deux\n\n"
        "```python\nprint('salut # todo')\n```\n", encoding="utf-8")
    typ = tmp_path / "t.typ"
    convert_file(md, typ, add_header=True)
    r = subprocess.run(["typst", "compile", str(typ)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
