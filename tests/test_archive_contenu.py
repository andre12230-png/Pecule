"""Ce que l'archive publiée accepte et refuse (outils/faire_archive.py)."""

import importlib.util
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]


def _outil():
    """Charge outils/faire_archive.py, qui n'est pas un module du programme."""
    spec = importlib.util.spec_from_file_location(
        "faire_archive", RACINE / "outils" / "faire_archive.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_les_icones_du_programme_sont_acceptees():
    """Les icônes de la nouvelle allure et leur licence, embarquées dans
    _internal/icones, bloquaient la fabrication de l'archive (29-12-2026)."""
    chemins = [f"_internal/icones/{f.name}"
               for f in (RACINE / "icones").iterdir() if f.is_file()]
    assert any(c.endswith(".svg") for c in chemins)
    assert _outil().fichiers_inattendus(chemins) == []


def test_un_fichier_de_donnees_reste_refuse():
    """L'exception des icônes ne doit rien laisser passer d'autre."""
    suspects = [
        "comptes.db",
        "_internal/releve.csv",
        "_internal/notes.txt",
        "_internal/dessin.svg",
        "_internal/icones/releve.txt",
        "_internal/icones/export.json",
        "_internal/icones/pieces/facture.svg",
        "pieces/facture.pdf",
    ]
    assert _outil().fichiers_inattendus(suspects) == suspects
