"""« Dupliquer… » au clic droit de l'onglet Opérations (05/11/2026).

Demande d'un utilisateur : deux achats le même jour dans le même magasin.
La copie s'ouvre dans « Nouvelle opération », déjà remplie ; rien n'est
écrit tant qu'on n'a pas cliqué sur Enregistrer, et la copie part non
pointée (elle n'a pas encore été vérifiée sur le relevé).
"""

from comptesbudget.database import Database


def _tx(**kw):
    base = {
        "id": "x", "date": "2026-06-01", "date_valeur": "2026-06-01",
        "libelle": "OP", "libelle_op": "OP", "reference": "", "type": "",
        "categorie": "Non classé", "sous_cat": "", "info": "",
        "montant": -10.0, "pointee": 0,
    }
    base.update(kw)
    return base


def _vue(tmp_path, *operations):
    from comptesbudget.ui.views.operations import OperationsView

    db = Database(str(tmp_path / "dupliquer.db"))
    for t in operations:
        db.insert_tx(t)
    vue = OperationsView(db)
    vue.period = "all"
    vue.reload_from_db()
    return db, vue


def _modele():
    return _tx(id="m1", date="2026-06-10", date_valeur="2026-06-10",
               libelle="MAGASIN", libelle_op="MAGASIN BRUT", type="Virement",
               categorie="Alimentation", sous_cat="Courses",
               info="première visite", montant=-25.0, pointee=1,
               reference="REF-BANQUE")


def test_menu_propose_dupliquer_pour_une_seule_operation(qapp, tmp_path):
    db, vue = _vue(tmp_path, _modele(),
                   _tx(id="m2", date="2026-06-11", date_valeur="2026-06-11"))
    vue.table.selectRow(0)
    intitules = [a.text() for a in vue._construire_menu().actions()]
    assert any("Dupliquer" in t for t in intitules)

    # Plusieurs lignes : dupliquer n'a pas de sens, l'entrée disparaît.
    vue.table.selectAll()
    intitules = [a.text() for a in vue._construire_menu().actions()]
    assert not any("Dupliquer" in t for t in intitules)


def test_fenetre_de_copie_pre_remplie(qapp):
    from comptesbudget.ui.dialogs import TxDialog

    dlg = TxDialog(None, None, ["Alimentation"], [_modele()],
                   modele=_modele())
    assert dlg.windowTitle() == "Nouvelle opération"
    assert dlg.libelle.text() == "MAGASIN"
    assert dlg.montant.value() == 25.0
    assert dlg.rb_debit.isChecked()
    assert dlg.cat.currentText() == "Alimentation"
    assert dlg.sous_cat.currentText() == "Courses"
    assert dlg.note.text() == "première visite"
    assert dlg.date_edit.date().toString("yyyy-MM-dd") == "2026-06-10"
    # Jamais recopié : le pointage (pas encore vérifiée sur le relevé).
    assert not dlg.pointee.isChecked()
    # C'est une création : le bouton « Enregistrer et nouvelle » est là.
    assert dlg.b_encore is not None


def test_dupliquer_enregistre_une_copie_distincte(qapp, tmp_path, monkeypatch):
    from comptesbudget.ui.views import operations

    db, vue = _vue(tmp_path, _modele())
    vue.table.selectRow(0)

    def exec_valide(dlg):
        dlg._validate_and_accept()
        return dlg.result()

    monkeypatch.setattr(operations.TxDialog, "exec", exec_valide)
    vue.dupliquer_selection()

    lignes = [dict(r) for r in db.list_tx()]
    assert len(lignes) == 2
    original = next(t for t in lignes if t["id"] == "m1")
    copie = next(t for t in lignes if t["id"] != "m1")
    # L'original est intact.
    assert original["pointee"] == 1
    assert original["reference"] == "REF-BANQUE"
    # La copie reprend l'essentiel, sans le pointage ni la référence bancaire.
    assert copie["libelle"] == "MAGASIN"
    assert copie["montant"] == -25.0
    assert copie["categorie"] == "Alimentation"
    assert copie["sous_cat"] == "Courses"
    assert copie["info"] == "première visite"
    assert copie["date"] == "2026-06-10"
    assert copie["pointee"] == 0
    assert copie["reference"] == ""


def test_dupliquer_annule_n_ecrit_rien(qapp, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QDialog
    from comptesbudget.ui.views import operations

    db, vue = _vue(tmp_path, _modele())
    vue.table.selectRow(0)
    monkeypatch.setattr(operations.TxDialog, "exec",
                        lambda dlg: QDialog.Rejected)
    vue.dupliquer_selection()
    assert len(db.list_tx()) == 1
