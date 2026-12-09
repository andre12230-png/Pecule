"""Dossier proposé par les fenêtres « Enregistrer sous » (essai à la main du
09/12/2026).

« Exporter vers une autre installation » et « Enregistrer en PDF… » donnaient
un nom de fichier sans dossier : Windows ouvrait alors le dossier depuis
lequel Pécule avait été lancé. Par les raccourcis, c'est le dossier du
programme ; lancé autrement, ce peut être C:\\Windows\\System32. Ils proposent
désormais le dossier Documents, comme l'export CSV de l'onglet Opérations.
Données inventées.
"""
import os

import pytest

from comptesbudget.database import Database


@pytest.fixture
def base(tmp_path):
    db = Database(str(tmp_path / "comptes.db"))
    db.set_setting("initial_date", "2026-01-01")
    db.set_setting("initial_balance", "100.0")
    db.insert_tx({"id": "a", "date": "2026-06-01", "date_valeur": "2026-06-01",
                  "libelle": "MAGASIN", "libelle_op": "MAGASIN",
                  "reference": "", "type": "", "categorie": "Non classé",
                  "sous_cat": "", "info": "", "montant": -10.0, "pointee": 1})
    return db


@pytest.fixture
def chemin_propose(monkeypatch):
    """Remplace la fenêtre « Enregistrer sous » : retient le chemin qu'elle
    aurait proposé (3e argument) et répond « Annuler »."""
    from PySide6.QtWidgets import QFileDialog
    vus = []

    def fausse_fenetre(*args, **kwargs):
        vus.append(args[2] if len(args) > 2 else kwargs.get("dir", ""))
        return "", ""
    monkeypatch.setattr(QFileDialog, "getSaveFileName", fausse_fenetre)
    return vus


def _documents() -> str:
    from PySide6.QtCore import QStandardPaths
    return QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation)


def _dans_documents(chemin: str) -> bool:
    return (os.path.isabs(chemin)
            and os.path.normcase(os.path.dirname(chemin))
            == os.path.normcase(os.path.normpath(_documents())))


def test_export_json_propose_le_dossier_documents(qapp, base, chemin_propose):
    from comptesbudget.ui.main_window import MainWindow
    fenetre = MainWindow(base)
    fenetre.action_export()
    assert len(chemin_propose) == 1
    assert _dans_documents(chemin_propose[0]), chemin_propose[0]
    assert os.path.basename(chemin_propose[0]) == "comptes_export.json"


def test_pdf_du_rapport_propose_le_dossier_documents(qapp, base, chemin_propose):
    from comptesbudget.ui.report import MonthlyReportDialog
    rapport = MonthlyReportDialog(None, base)
    rapport._save_pdf()
    assert len(chemin_propose) == 1
    assert _dans_documents(chemin_propose[0]), chemin_propose[0]
    assert os.path.basename(chemin_propose[0]) == rapport.nom_pdf()


def test_pdf_de_la_recherche_propose_le_dossier_documents(qapp, base,
                                                          chemin_propose):
    """Une autre fenêtre d'aperçu : la règle vaut pour toutes (classe
    commune FenetreApercu)."""
    from comptesbudget.ui.search import ApercuRecherche, GlobalSearchDialog
    recherche = GlobalSearchDialog(None, base)
    apercu = ApercuRecherche(None, base, recherche)
    apercu._save_pdf()
    assert len(chemin_propose) == 1
    assert _dans_documents(chemin_propose[0]), chemin_propose[0]
    assert os.path.basename(chemin_propose[0]) == "recherche.pdf"


def test_export_csv_reste_dans_documents(qapp, base, chemin_propose):
    """Témoin : l'export CSV des Opérations le faisait déjà."""
    from comptesbudget.ui.views.operations import OperationsView
    vue = OperationsView(base)
    vue.period = "all"
    vue.reload_from_db()
    vue.exporter_csv()
    assert len(chemin_propose) == 1
    assert _dans_documents(chemin_propose[0]), chemin_propose[0]
