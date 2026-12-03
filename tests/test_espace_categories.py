"""La barre d'espace doit s'insérer dans les champs Catégorie et
Sous-catégorie de la fenêtre « Nouvelle opération » (signalé par un
utilisateur le 03-12-2026).

Constat rapporté : en tapant une catégorie ou une sous-catégorie qui
contient une espace (« Petits frais »), l'espace ne s'écrit pas.

Ce test simule la frappe au clavier (touches réelles, pas une écriture
directe dans le champ) et vérifie que le texte tapé est bien complet.
Les valeurs sont inventées et rondes ; aucune donnée réelle.
"""
import pytest
from PySide6.QtTest import QTest

import comptesbudget.ui.dialogs as module_dialogs
from comptesbudget.ui.dialogs import TxDialog

CATEGORIES = ["Loisirs", "Transports", "Maison"]
# Une opération déjà classée, pour que la sous-catégorie soit proposée.
HISTORIQUE = [{"id": "1", "date": "2026-10-01", "libelle": "MAGASIN",
               "montant": -10.0, "categorie": "Maison",
               "sous_cat": "Petit outillage", "type": "Carte"}]


@pytest.fixture(autouse=True)
def sans_message_bloquant(monkeypatch):
    """Évite que les messages d'alerte bloquent le test."""
    monkeypatch.setattr(module_dialogs.QMessageBox, "warning",
                        staticmethod(lambda *a, **k: None))
    monkeypatch.setattr(module_dialogs, "confirmer", lambda *a, **k: True)
    yield
    from PySide6.QtWidgets import QApplication
    for fenetre in QApplication.topLevelWidgets():
        fenetre.close()


def _taper(qapp, combo, texte):
    """Vide la case, puis tape le texte touche par touche, comme au clavier."""
    combo.setCurrentIndex(-1)
    combo.setEditText("")
    combo.lineEdit().setFocus()
    QTest.keyClicks(combo.lineEdit(), texte)
    qapp.processEvents()
    return combo.lineEdit().text()


def test_espace_s_insere_dans_la_categorie(qapp):
    """Taper « Petits frais » dans Catégorie garde l'espace."""
    dlg = TxDialog(None, None, CATEGORIES, HISTORIQUE)
    dlg.show()
    qapp.processEvents()
    tape = _taper(qapp, dlg.cat, "Petits frais")
    dlg.hide()
    assert tape == "Petits frais"


def test_espace_s_insere_dans_la_sous_categorie(qapp):
    """Taper « Petit outil » puis une espace puis « 2 » dans Sous-catégorie."""
    dlg = TxDialog(None, None, CATEGORIES, HISTORIQUE)
    dlg.show()
    qapp.processEvents()
    dlg.cat.setCurrentText("Maison")
    qapp.processEvents()
    tape = _taper(qapp, dlg.sous_cat, "Petit outil 2")
    dlg.hide()
    assert tape == "Petit outil 2"
