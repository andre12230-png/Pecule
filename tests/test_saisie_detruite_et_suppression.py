"""Deux défauts du contrôle à la main du 16-12-2026.

1. « Une erreur inattendue » : détruire une fenêtre de saisie où la catégorie
   tapée ne différait d'un nom connu que par les majuscules levait une erreur
   (`retablir`, « QLineEdit already deleted »).
2. La question avant de supprimer une opération ne disait pas laquelle.
"""
import sys
from datetime import date

from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QComboBox, QDialog, QLineEdit, QVBoxLayout


def test_detruire_la_fenetre_de_saisie_sans_erreur(qapp, monkeypatch):
    from comptesbudget.ui.dialogs import garder_la_frappe
    erreurs = []
    monkeypatch.setattr(sys, "excepthook",
                        lambda t, v, tb: erreurs.append(f"{t.__name__}: {v}"))
    dlg = QDialog()
    mise_en_page = QVBoxLayout(dlg)
    autre = QLineEdit()
    combo = QComboBox()
    combo.setEditable(True)
    combo.addItems(["", "Alimentation", "Transports"])
    garder_la_frappe(combo)
    mise_en_page.addWidget(autre)
    mise_en_page.addWidget(combo)
    dlg.show()
    QTest.qWaitForWindowExposed(dlg)
    combo.setFocus()
    combo.lineEdit().selectAll()
    QTest.keyClicks(combo.lineEdit(), "alimentation")
    dlg.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    qapp.processEvents()
    assert erreurs == []


def test_la_question_de_suppression_nomme_l_operation(qapp, tmp_path,
                                                      monkeypatch):
    from comptesbudget.database import Database
    from comptesbudget.ui.views import operations
    db = Database(str(tmp_path / "t.db"))
    jour = date.today().isoformat()
    db.insert_tx({
        "id": "a", "date": jour, "date_valeur": jour,
        "libelle": "Librairie", "libelle_op": "LIBRAIRIE", "reference": "",
        "type": "", "categorie": "Loisirs", "sous_cat": "", "info": "",
        "montant": -30.0, "pointee": 0})
    questions = []
    monkeypatch.setattr(
        operations, "confirmer",
        lambda parent, titre, question, **k: questions.append(question))
    vue = operations.OperationsView(db)
    vue.reload_from_db()
    vue.table.selectRow(0)
    vue.delete_selected()
    assert len(questions) == 1
    assert "Librairie" in questions[0] and "30,00" in questions[0]
    assert list(db.list_tx()), "refusée : rien n'est supprimé"
