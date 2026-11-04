"""Virement de compte à compte : deux opérations liées, créées d'un seul geste.

La sortie et l'entrée sont des opérations ordinaires, marquées « prévues » pour
que le relevé vienne les compléter au lieu de les doublonner. Le lien sert à
corriger et à supprimer les deux d'un coup. Un côté déjà pointé fait foi : il
correspond au relevé, il n'est plus changé depuis l'autre compte."""
import sqlite3

import pytest
from PySide6.QtCore import QDate
from PySide6.QtWidgets import QDialog

from comptesbudget.csv_import import import_csv
from comptesbudget.database import Database
from comptesbudget.sync import db_snapshot, merge_remote_into_db
from comptesbudget.ui import dialogs
from comptesbudget.ui.dialogs import VirementDialog
from comptesbudget.ui.main_window import MainWindow
from comptesbudget.ui.views import operations


@pytest.fixture
def base(tmp_path):
    db = Database(str(tmp_path / "comptes.db"))
    courant = db.compte_id
    epargne = db.add_compte("Épargne", 0.0, "2026-01-01")
    db.update_compte(courant, {"nom": "Courant"})
    yield db, courant, epargne
    db.conn.close()


def _ligne(db, tx_id):
    return dict(db.conn.execute(
        "SELECT * FROM transactions WHERE id = ?", (tx_id,)).fetchone())


def test_le_virement_cree_les_deux_operations_liees(base):
    db, courant, epargne = base
    sortie, entree = db.creer_virement(courant, epargne, "2026-08-10", 250.0,
                                       note="Vacances")
    a, b = _ligne(db, sortie), _ligne(db, entree)
    assert (a["compte_id"], a["montant"]) == (courant, -250.0)
    assert (b["compte_id"], b["montant"]) == (epargne, 250.0)
    assert a["libelle"] == "Virement vers Épargne"
    assert b["libelle"] == "Virement depuis Courant"
    assert (a["type"], b["type"]) == ("Virement", "Virement recu")
    for t in (a, b):
        assert t["categorie"] == "Virements internes"
        assert t["info"] == "Vacances"
        assert (t["date"], t["date_valeur"]) == ("2026-08-10", "2026-08-10")
        assert (t["prevue"], t["pointee"]) == (1, 0)
    assert a["virement_lie"] == entree and b["virement_lie"] == sortie


def test_un_virement_sur_le_meme_compte_est_refuse(base):
    db, courant, _ = base
    with pytest.raises(ValueError):
        db.creer_virement(courant, courant, "2026-08-10", 250.0)


def test_corriger_un_cote_corrige_l_autre(base):
    db, courant, epargne = base
    sortie, entree = db.creer_virement(courant, epargne, "2026-08-10", 250.0)
    etat = db.modifier_avec_liee(sortie, {
        "date": "2026-08-12", "date_valeur": "2026-08-13", "montant": -300.0})
    assert etat == "repercutee"
    b = _ligne(db, entree)
    assert (b["date"], b["date_valeur"], b["montant"]) == (
        "2026-08-12", "2026-08-13", 300.0)


def test_changer_autre_chose_ne_touche_pas_l_autre_cote(base):
    db, courant, epargne = base
    sortie, entree = db.creer_virement(courant, epargne, "2026-08-10", 250.0)
    assert db.modifier_avec_liee(sortie, {"libelle": "Pour les vacances"}) == ""
    assert _ligne(db, entree)["libelle"] == "Virement depuis Courant"


def test_un_cote_deja_pointe_n_est_pas_change(base):
    db, courant, epargne = base
    sortie, entree = db.creer_virement(courant, epargne, "2026-08-10", 250.0)
    db.toggle_pointee(entree)
    assert db.modifier_avec_liee(sortie, {"montant": -300.0}) == "protegee"
    assert _ligne(db, entree)["montant"] == 250.0


def test_une_operation_ordinaire_se_modifie_comme_avant(base):
    db, _, _ = base
    db.insert_tx({"id": "x", "date": "2026-08-10", "date_valeur": "2026-08-10",
                  "libelle": "Pain", "libelle_op": "Pain", "reference": "",
                  "type": "", "categorie": "Alimentation", "sous_cat": "",
                  "info": "", "montant": -5.0, "pointee": 0})
    assert db.modifier_avec_liee("x", {"montant": -6.0}) == ""
    assert _ligne(db, "x")["montant"] == -6.0


def test_le_releve_complete_chaque_cote_sans_doublon(base, tmp_path):
    """Le piège de la fonction : l'import apporte ensuite les mêmes lignes."""
    db, courant, epargne = base
    sortie, entree = db.creer_virement(courant, epargne, "2026-08-10", 250.0)

    def releve(nom, ligne):
        p = tmp_path / nom
        p.write_text("Date;Libelle;Montant;Pointage operation\n" + ligne,
                     encoding="utf-8")
        return str(p)

    db.set_compte_courant(courant)
    res = import_csv(releve("a.csv", "12/08/2026;VIR SEPA EMIS 123;-250,00;x\n"), db)
    assert (res.importees, res.rapprochees) == (0, 1)
    db.set_compte_courant(epargne)
    res = import_csv(releve("b.csv", "13/08/2026;VIR SEPA RECU 456;250,00;x\n"), db)
    assert (res.importees, res.rapprochees) == (0, 1)

    a, b = _ligne(db, sortie), _ligne(db, entree)
    assert (a["date"], b["date"]) == ("2026-08-12", "2026-08-13")
    assert (a["pointee"], a["prevue"], b["pointee"], b["prevue"]) == (1, 0, 1, 0)
    assert a["libelle"] == "Virement vers Épargne"
    assert a["categorie"] == b["categorie"] == "Virements internes"
    assert a["virement_lie"] == entree and b["virement_lie"] == sortie
    assert db.nb_operations(courant) == db.nb_operations(epargne) == 1


def test_le_lien_survit_a_un_export_fusionne(base, tmp_path):
    db, courant, epargne = base
    sortie, entree = db.creer_virement(courant, epargne, "2026-08-10", 250.0)
    export = db_snapshot(db)
    autre = Database(str(tmp_path / "autre.db"))
    merge_remote_into_db(autre, export)
    assert _ligne(autre, sortie)["virement_lie"] == entree
    autre.conn.close()


def test_un_export_d_avant_le_virement_se_fusionne_encore(base, tmp_path):
    db, courant, epargne = base
    db.creer_virement(courant, epargne, "2026-08-10", 250.0)
    export = db_snapshot(db)
    for t in export["transactions"]:
        del t["virement_lie"]
    autre = Database(str(tmp_path / "autre.db"))
    merge_remote_into_db(autre, export)
    lignes = autre.conn.execute(
        "SELECT virement_lie FROM transactions").fetchall()
    assert [r[0] for r in lignes] == ["", ""]
    autre.conn.close()


def test_une_base_d_avant_le_virement_garde_tout(tmp_path):
    chemin = str(tmp_path / "ancienne.db")
    db = Database(chemin)
    db.insert_tx({"id": "x", "date": "2026-08-10", "date_valeur": "2026-08-10",
                  "libelle": "Pain", "libelle_op": "Pain", "reference": "",
                  "type": "", "categorie": "Alimentation", "sous_cat": "",
                  "info": "", "montant": -5.0, "pointee": 1})
    db.conn.close()
    brut = sqlite3.connect(chemin)
    brut.execute("ALTER TABLE transactions DROP COLUMN virement_lie")
    brut.commit()
    brut.close()

    db = Database(chemin)
    t = _ligne(db, "x")
    assert (t["libelle"], t["montant"], t["pointee"]) == ("Pain", -5.0, 1)
    assert t["virement_lie"] == ""
    assert db.operation_liee("x") is None
    db.conn.close()


def test_supprimer_un_compte_laisse_l_autre_cote_utilisable(base):
    db, courant, epargne = base
    sortie, _ = db.creer_virement(courant, epargne, "2026-08-10", 250.0)
    db.delete_compte(epargne)
    assert db.operation_liee(sortie) is None
    assert db.modifier_avec_liee(sortie, {"montant": -300.0}) == ""
    assert _ligne(db, sortie)["montant"] == -300.0


# ── À l'écran ───────────────────────────────────────────────────────────────

def _vue(db, monkeypatch):
    monkeypatch.setattr(MainWindow, "_premier_lancement", lambda self: None)
    w = MainWindow(db)
    w.ops_view.reload_from_db()
    return w, w.ops_view


def test_le_bouton_n_existe_qu_a_partir_de_deux_comptes(tmp_path, monkeypatch, qapp):
    db = Database(str(tmp_path / "comptes.db"))
    _, vue = _vue(db, monkeypatch)
    assert vue.btn_virement.isHidden()
    db.add_compte("Épargne", 0.0, "2026-01-01")
    vue.reload_from_db()
    assert not vue.btn_virement.isHidden()
    db.conn.close()


def test_le_formulaire_propose_le_compte_affiche_puis_un_autre(base, qapp):
    db, courant, epargne = base
    dlg = VirementDialog(None, db.list_comptes(), epargne)
    assert dlg.de.currentData() == epargne
    assert dlg.vers.currentData() == courant


def test_le_formulaire_refuse_deux_fois_le_meme_compte(base, qapp, monkeypatch):
    db, courant, _ = base
    avis = []
    monkeypatch.setattr(dialogs.QMessageBox, "warning",
                        lambda *a, **k: avis.append(a[1]))
    dlg = VirementDialog(None, db.list_comptes(), courant)
    dlg.montant.setValue(100.0)
    dlg.vers.setCurrentIndex(dlg.de.currentIndex())
    dlg.accept()
    assert avis == ["Comptes identiques"]
    assert dlg.result() != QDialog.Accepted


def test_le_formulaire_refuse_un_montant_nul(base, qapp, monkeypatch):
    db, courant, _ = base
    avis = []
    monkeypatch.setattr(dialogs.QMessageBox, "warning",
                        lambda *a, **k: avis.append(a[1]))
    dlg = VirementDialog(None, db.list_comptes(), courant)
    dlg.accept()
    assert avis == ["Montant manquant"]


def test_le_bouton_cree_le_virement(base, qapp, monkeypatch):
    db, courant, epargne = base
    _, vue = _vue(db, monkeypatch)

    def remplir(dlg):
        dlg.date.setDate(QDate(2026, 8, 10))
        dlg.montant.setValue(100.0)
        dlg.note.setText("Vacances")
        dlg.accept()          # la fenêtre écrit avant de se fermer (T05)
        return dlg.result()

    monkeypatch.setattr(operations.VirementDialog, "exec", remplir)
    vue.ajouter_virement()
    assert db.nb_operations(courant) == db.nb_operations(epargne) == 1
    assert vue.transactions[0]["libelle"] == "Virement vers Épargne"


def _selectionner_tout(vue, monkeypatch, ids):
    monkeypatch.setattr(vue, "selected_tx_ids", lambda: ids)


def test_supprimer_retire_les_deux_et_annuler_les_remet(base, qapp, monkeypatch):
    db, courant, epargne = base
    sortie, entree = db.creer_virement(courant, epargne, "2026-08-10", 250.0)
    _, vue = _vue(db, monkeypatch)
    _selectionner_tout(vue, monkeypatch, [sortie])
    questions = []
    monkeypatch.setattr(operations, "confirmer",
                        lambda p, t, q, **k: questions.append(q) or True)

    vue.delete_selected()
    assert "Épargne" in questions[0] and "supprimée aussi" in questions[0]
    assert db.nb_operations(courant) == db.nb_operations(epargne) == 0

    vue.annuler_suppression()
    assert db.nb_operations(courant) == db.nb_operations(epargne) == 1
    assert db.operation_liee(sortie)["id"] == entree


def test_supprimer_garde_le_cote_deja_pointe(base, qapp, monkeypatch):
    db, courant, epargne = base
    sortie, entree = db.creer_virement(courant, epargne, "2026-08-10", 250.0)
    db.toggle_pointee(entree)
    _, vue = _vue(db, monkeypatch)
    _selectionner_tout(vue, monkeypatch, [sortie])
    questions = []
    monkeypatch.setattr(operations, "confirmer",
                        lambda p, t, q, **k: questions.append(q) or True)

    vue.delete_selected()
    assert "conservée" in questions[0]
    assert db.nb_operations(courant) == 0
    assert db.nb_operations(epargne) == 1
