"""La fenêtre « Ventiler l'opération » (contrôle à la main du 16-12-2026).

Les lignes s'écrasaient à partir de la troisième part, et Entrée ajoutait
une part quand le curseur venait de quitter un montant.
"""
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QDialog, QWidget


def _fenetre(qapp):
    from comptesbudget.ui.dialogs import VentilationDialog
    parent = QWidget()
    tx = {"id": "x", "libelle": "Magasin", "date": "2026-12-01",
          "montant": -100.0, "categorie": "Alimentation", "sous_cat": ""}
    dlg = VentilationDialog(parent, tx, [], ["Alimentation", "Loisirs"], [])
    dlg.show()
    qapp.processEvents()
    return parent, dlg


def test_les_parts_ne_se_chevauchent_pas(qapp):
    _parent, dlg = _fenetre(qapp)
    for _ in range(3):
        dlg.btn_ajouter.click()
        qapp.processEvents()
    lignes = [ligne.widget for ligne in dlg.lignes]
    assert len(lignes) == 5
    for ligne in lignes:
        assert ligne.height() >= ligne.minimumSizeHint().height()
    for dessus, dessous in zip(lignes, lignes[1:]):
        assert dessus.geometry().bottom() < dessous.geometry().top()
    dlg.done(0)


def test_entree_sur_ajouter_une_part_enregistre(qapp):
    _parent, dlg = _fenetre(qapp)
    dlg.lignes[1].cat.setCurrentText("Loisirs")
    dlg.lignes[1].montant.setValue(30.0)
    dlg.btn_ajouter.setFocus()
    QTest.keyClick(dlg.btn_ajouter, Qt.Key_Return)
    assert len(dlg.lignes) == 2
    assert dlg.result() == QDialog.Accepted
    dlg.done(0)


def test_la_barre_d_espace_ajoute_toujours_une_part(qapp):
    _parent, dlg = _fenetre(qapp)
    dlg.btn_ajouter.setFocus()
    QTest.keyClick(dlg.btn_ajouter, Qt.Key_Space)
    assert len(dlg.lignes) == 3
    dlg.done(0)     # fermeture sans la question « non enregistrée »
