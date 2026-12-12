"""Saisie du montant d'une opération (12-12-2026, retour d'un utilisateur).

Deux gênes : un clic dans le montant « 0,00 € » laissait le curseur au milieu
du zéro, et les chiffres tapés étaient refusés ; Entrée, juste après le
montant, lançait « Enregistrer » et répondait « Indiquez un libellé ».
"""

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox

from comptesbudget.ui.dialogs import TxDialog


@pytest.fixture
def dlg(qapp):
    """« Nouvelle opération », affichée et active : sans cela, pas de curseur.
    Elle est cachée à la fin, pour ne pas demander « Fermer quand même ? »."""
    fenetre = TxDialog()
    fenetre.show()
    fenetre.activateWindow()
    fenetre.date_edit.setFocus()
    QApplication.processEvents()
    yield fenetre
    fenetre.hide()


def _cliquer_au_bout(champ):
    """Un clic à droite du montant affiché, comme le ferait la souris."""
    case = champ.lineEdit()
    QTest.mouseClick(case, Qt.LeftButton, Qt.NoModifier,
                     case.rect().center())
    QApplication.processEvents()


def test_un_clic_puis_des_chiffres_remplacent_le_zero(dlg):
    _cliquer_au_bout(dlg.montant)
    QTest.keyClicks(dlg.montant.lineEdit(), "25")
    dlg.montant.interpretText()
    assert dlg.montant.value() == 25.0


def test_entree_apres_le_montant_passe_au_libelle(dlg, monkeypatch):
    messages = []
    monkeypatch.setattr(QMessageBox, "warning",
                        lambda *a, **k: messages.append(a[1]))
    dlg.montant.setFocus(Qt.TabFocusReason)
    QApplication.processEvents()
    QTest.keyClicks(dlg.montant.lineEdit(), "25")
    QTest.keyClick(dlg.montant.lineEdit(), Qt.Key_Return)
    QApplication.processEvents()
    assert messages == []
    assert dlg.focusWidget() is dlg.libelle
    assert dlg.montant.value() == 25.0
    assert dlg.result() != QDialog.Accepted


def test_entree_enregistre_quand_le_libelle_est_deja_rempli(dlg):
    """Modification ou copie d'une opération : corriger le montant puis Entrée
    enregistre, comme avant."""
    dlg.libelle.setText("Boulangerie")
    dlg.montant.setFocus(Qt.TabFocusReason)
    QApplication.processEvents()
    QTest.keyClicks(dlg.montant.lineEdit(), "25")
    QTest.keyClick(dlg.montant.lineEdit(), Qt.Key_Return)
    QApplication.processEvents()
    assert dlg.result() == QDialog.Accepted
