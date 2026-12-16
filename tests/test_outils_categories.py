"""Les deux outils de catégories de « Mettre au propre » ne défont pas un
classement choisi (contrôle à la main du 16-12-2026).

« Suggérer des catégories » proposait de recatégoriser toute opération dont
le libellé évoquait une autre catégorie, tout coché, « Appliquer » par
défaut. « Nettoyer les catégories » regroupait d'office « Banque » ou
« assurances » sous « Banque et assurances ».
"""
import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QDialog

from comptesbudget.database import Database


def _tx(ident, libelle, categorie, montant=-20.0):
    return {
        "id": ident, "date": "2026-06-10", "date_valeur": "2026-06-10",
        "libelle": libelle, "libelle_op": libelle, "reference": "", "type": "",
        "categorie": categorie, "sous_cat": "", "info": "", "montant": montant,
        "pointee": 0,
    }


def _base(tmp_path, *operations):
    db = Database(str(tmp_path / "t.db"))
    for op in operations:
        db.insert_tx(op)
    return db


def _categories(db):
    return {t["id"]: t["categorie"] for t in (dict(r) for r in db.list_tx())}


# ── Suggérer des catégories ─────────────────────────────────────────────

def test_suggestions_seulement_pour_les_operations_non_classees(tmp_path):
    from comptesbudget.ui.main_window import suggestions_harmonisation
    db = _base(
        tmp_path,
        _tx("choisie1", "FRAIS DE TENUE DE COMPTE", "Banque"),
        _tx("choisie2", "AMAZON", "Fournitures du club"),
        _tx("vide", "CARREFOUR", ""),
        _tx("non-classee", "PHARMACIE DU CENTRE", "Non classé"),
    )
    proposees = {t["id"]: cat for t, cat in suggestions_harmonisation(db)}
    assert proposees == {"vide": "Alimentation", "non-classee": "Santé"}


def test_suggestions_sans_les_categories_masquees(tmp_path):
    from comptesbudget.ui.main_window import suggestions_harmonisation
    db = _base(tmp_path,
               _tx("frais", "FRAIS DE TENUE DE COMPTE", "Non classé"),
               _tx("courses", "CARREFOUR", "Non classé"))
    db.set_categories_masquees(["Banque et assurances"])
    assert [t["id"] for t, _c in suggestions_harmonisation(db)] == ["courses"]


def test_suggerer_entree_n_applique_rien(qapp, tmp_path):
    from comptesbudget.ui.assistants import HarmonizeDialog
    dlg = HarmonizeDialog(None, [(_tx("a", "CARREFOUR", ""), "Alimentation")])
    assert dlg.windowTitle() == "Suggérer des catégories"
    dlg.show()
    dlg.table.setFocus()
    QTest.keyClick(dlg.table, Qt.Key_Return)
    assert not dlg.isVisible()
    assert dlg.result() == QDialog.Rejected


# ── Nettoyer les catégories ─────────────────────────────────────────────

# (identifiant, catégorie, cochée d'avance ?)
NOMS = [
    ("majuscules", "ALIMENTATION", True),
    ("accent", "sante", True),
    ("releve", "A categoriser - sortie d'argent", True),
    ("banque", "Banque", False),
    ("assurances", "assurances", False),
    ("maison", "Maison", False),
]


def _fenetre_nettoyage(db):
    from comptesbudget.ui.assistants import NettoyageCategoriesDialog
    from comptesbudget.ui.main_window import changements_de_nettoyage
    return NettoyageCategoriesDialog(
        None, changements_de_nettoyage(db.list_tx_deplie()))


def _base_noms(tmp_path):
    return _base(tmp_path,
                 *[_tx(ident, "ESSAI", cat) for ident, cat, _c in NOMS])


def test_nettoyer_ne_coche_que_les_differences_d_ecriture(qapp, tmp_path):
    dlg = _fenetre_nettoyage(_base_noms(tmp_path))
    coches = {ligne["id"] for ligne, _ancien, _nouveau in dlg.selected()}
    assert coches == {ident for ident, _cat, cochee in NOMS if cochee}
    # Les regroupements restent proposés, à cocher si on le veut.
    assert dlg.model.rowCount() == len(NOMS)


def test_nettoyer_rien_de_coche_rien_a_appliquer(qapp, tmp_path):
    dlg = _fenetre_nettoyage(
        _base(tmp_path, _tx("banque", "ESSAI", "Banque")))
    assert not dlg.selected()
    assert not dlg.btn_apply.isEnabled()
    dlg.model.item(0, 0).setCheckState(Qt.Checked)
    assert dlg.btn_apply.isEnabled()
    assert [n for _l, _a, n in dlg.selected()] == ["Banque et assurances"]


def test_nettoyer_entree_n_applique_rien(qapp, tmp_path):
    dlg = _fenetre_nettoyage(_base_noms(tmp_path))
    dlg.show()
    dlg.table.setFocus()
    QTest.keyClick(dlg.table, Qt.Key_Return)
    assert not dlg.isVisible()
    assert dlg.result() == QDialog.Rejected


@pytest.fixture
def fenetre_noms(qapp, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    from comptesbudget.ui.main_window import MainWindow
    monkeypatch.setattr(MainWindow, "_premier_lancement", lambda self: None)
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    w = MainWindow(_base_noms(tmp_path))
    yield w
    w.close()


def test_nettoyer_valide_sans_toucher_aux_regroupements(fenetre_noms,
                                                        monkeypatch):
    from comptesbudget.ui.assistants import NettoyageCategoriesDialog
    monkeypatch.setattr(NettoyageCategoriesDialog, "exec",
                        lambda self: QDialog.Accepted)
    fenetre_noms.action_clean_cats()
    assert _categories(fenetre_noms.db) == {
        "majuscules": "Alimentation", "accent": "Santé",
        "releve": "Non classé", "banque": "Banque",
        "assurances": "assurances", "maison": "Maison",
    }
