"""Nouvelle allure (1.43.0) : les écrans ne sont plus des onglets, et le
bandeau de gauche n'est plus un « menu ». Aucun texte montré à
l'utilisateur ne doit encore dire « onglet » ou « menu de gauche » : le
13-12-2026, le Bilan proposait encore « Voir l'onglet Budget ».

Le test lit toutes les chaînes du code de l'appli, sauf les descriptions
de fonctions (docstrings), qui ne s'affichent pas."""

import ast
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent / "comptesbudget"
MOTS = ("onglet", "menu de gauche")


def _docstrings(arbre):
    """Les chaînes qui sont des descriptions de module, classe ou fonction."""
    vues = set()
    for noeud in ast.walk(arbre):
        if isinstance(noeud, (ast.Module, ast.ClassDef, ast.FunctionDef,
                              ast.AsyncFunctionDef)):
            corps = getattr(noeud, "body", [])
            if (corps and isinstance(corps[0], ast.Expr)
                    and isinstance(corps[0].value, ast.Constant)):
                vues.add(id(corps[0].value))
    return vues


def _textes_fautifs():
    fautes = []
    for fichier in sorted(RACINE.rglob("*.py")):
        arbre = ast.parse(fichier.read_text(encoding="utf-8"))
        docs = _docstrings(arbre)
        for noeud in ast.walk(arbre):
            if (isinstance(noeud, ast.Constant) and isinstance(noeud.value, str)
                    and id(noeud) not in docs):
                texte = noeud.value.lower()
                if any(m in texte for m in MOTS):
                    fautes.append(f"{fichier.relative_to(RACINE)}:{noeud.lineno} "
                                  f"{noeud.value[:70]!r}")
    return fautes


def test_aucun_texte_ne_parle_d_onglet_ni_de_menu_de_gauche():
    fautes = _textes_fautifs()
    assert not fautes, "\n".join(fautes)
