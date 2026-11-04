"""Tests des corrections de l'audit indépendant du 04-11-2026.

T01 — fusionner un ancien export ne doit pas écraser les budgets plus
récents d'un autre compte : la décision se prend compte par compte, et ne
dépend plus du compte affiché au moment de la fusion.
"""
import pytest

from comptesbudget.database import Database
from comptesbudget.sync import db_snapshot, merge_remote_into_db

# Dates inventées : réglage local récent, export ancien.
DATE_LOCALE = "2026-10-01T10:00:00"
DATE_ANCIENNE = "2020-01-01T10:00:00"


def _deux_comptes(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    c1 = db.compte_id
    c2 = db.add_compte("Second", 500.0, "2026-01-01")
    return db, c1, c2


def _export_ancien(db, budgets_par_compte):
    """Export de la base elle-même, vieilli, avec d'autres budgets."""
    data = db_snapshot(db)
    data["budgets_par_compte"] = budgets_par_compte
    data["budgets"] = {}
    data["budgets_updated_at"] = DATE_ANCIENNE
    return data


# ── T01 : budgets d'un autre compte ─────────────────────────────────

@pytest.mark.parametrize("compte_affiche", ["c1", "c2"])
def test_fusion_ancienne_garde_le_budget_recent_d_un_autre_compte(
        tmp_path, compte_affiche):
    db, c1, c2 = _deux_comptes(tmp_path)
    # Le premier compte n'a aucun budget ; le second a un budget de 50.
    db.set_budgets_compte(c2, {"Loisirs": 50.0})
    db.set_setting("_meta_budgets_updated_at", DATE_LOCALE)
    export = _export_ancien(db, {c2: {"Loisirs": 100.0}})

    db.set_compte_courant(c1 if compte_affiche == "c1" else c2)
    merge_remote_into_db(db, export)

    # Quel que soit le compte affiché, le budget récent reste à 50.
    assert db.list_budgets_all().get(c2) == {"Loisirs": 50.0}


def test_fusion_ancienne_remplit_un_compte_sans_budget(tmp_path):
    db, c1, c2 = _deux_comptes(tmp_path)
    db.set_budgets_compte(c2, {"Loisirs": 50.0})
    db.set_setting("_meta_budgets_updated_at", DATE_LOCALE)
    export = _export_ancien(db, {c1: {"Alimentation": 300.0},
                                 c2: {"Loisirs": 100.0}})

    merge_remote_into_db(db, export)

    tous = db.list_budgets_all()
    # Le compte vide reçoit ceux du fichier : il n'avait rien à perdre.
    assert tous.get(c1) == {"Alimentation": 300.0}
    # L'autre garde les siens, plus récents.
    assert tous.get(c2) == {"Loisirs": 50.0}


def test_fusion_ancienne_ne_fait_pas_reculer_la_date_des_budgets(tmp_path):
    db, c1, c2 = _deux_comptes(tmp_path)
    db.set_budgets_compte(c2, {"Loisirs": 50.0})
    db.set_setting("_meta_budgets_updated_at", DATE_LOCALE)
    export = _export_ancien(db, {c1: {"Alimentation": 300.0}})

    merge_remote_into_db(db, export)

    assert db.get_setting("_meta_budgets_updated_at") == DATE_LOCALE


def test_base_neuve_recoit_tous_les_budgets_d_un_export_ancien(tmp_path):
    # Restauration sur une base neuve : rien à perdre, tout s'applique.
    db, c1, c2 = _deux_comptes(tmp_path)
    export = _export_ancien(db, {c1: {"Alimentation": 300.0},
                                 c2: {"Loisirs": 100.0}})

    merge_remote_into_db(db, export)

    assert db.list_budgets_all() == {c1: {"Alimentation": 300.0},
                                     c2: {"Loisirs": 100.0}}


def test_export_plus_recent_remplace_les_budgets(tmp_path):
    db, c1, c2 = _deux_comptes(tmp_path)
    db.set_budgets_compte(c2, {"Loisirs": 50.0})
    db.set_setting("_meta_budgets_updated_at", DATE_ANCIENNE)
    export = _export_ancien(db, {c2: {"Loisirs": 100.0}})
    export["budgets_updated_at"] = DATE_LOCALE

    merge_remote_into_db(db, export)

    assert db.list_budgets_all().get(c2) == {"Loisirs": 100.0}
    assert db.get_setting("_meta_budgets_updated_at") == DATE_LOCALE


# ── T05 : une écriture qui échoue ne perd plus la saisie ────────────
#
# Avant, la fenêtre se fermait d'abord, puis Pécule écrivait dans la base :
# si l'écriture échouait (base occupée, disque plein…), ce qui avait été
# tapé était perdu. Désormais la fenêtre écrit elle-même au clic sur
# « Enregistrer » et reste ouverte, saisie intacte, si l'écriture échoue.

import sqlite3  # noqa: E402

from PySide6.QtWidgets import QDialog  # noqa: E402

from comptesbudget.ui import dialogs  # noqa: E402
from comptesbudget.ui.views import operations  # noqa: E402

BASE_OCCUPEE = sqlite3.OperationalError("database is locked")


@pytest.fixture
def avis(monkeypatch):
    """Retient les titres des avertissements au lieu de les afficher."""
    titres = []

    def noter(parent, titre, texte, *a, **k):
        titres.append((titre, texte))

    monkeypatch.setattr(dialogs.QMessageBox, "warning", noter)
    monkeypatch.setattr(operations.QMessageBox, "warning", noter)
    monkeypatch.setattr(operations.QMessageBox, "information",
                        lambda *a, **k: None)
    monkeypatch.setattr(dialogs, "alerte_sens_saisie", lambda *a, **k: None)
    return titres


def _panne_puis_reprise(monkeypatch, db, methode):
    """La méthode d'écriture `methode` échoue une fois, puis marche."""
    vraie = getattr(db, methode)
    essais = {"n": 0}

    def ecrire(*a, **k):
        essais["n"] += 1
        if essais["n"] == 1:
            raise BASE_OCCUPEE
        return vraie(*a, **k)

    monkeypatch.setattr(db, methode, ecrire)
    return essais


def test_ajout_qui_echoue_garde_la_fenetre_et_la_saisie(
        tmp_path, qapp, monkeypatch, avis):
    db = Database(str(tmp_path / "t.db"))
    vue = operations.OperationsView(db)
    _panne_puis_reprise(monkeypatch, db, "insert_tx")
    constats = {}

    def remplir_et_enregistrer(dlg):
        dlg.libelle.setText("BOULANGERIE")
        dlg.montant.setValue(12.0)
        dlg._validate_and_accept()          # 1er essai : la base est occupée
        constats["ouverte"] = dlg.result() != QDialog.Accepted
        constats["libelle"] = dlg.libelle.text()
        constats["en_base"] = len(db.list_tx())
        dlg._validate_and_accept()          # 2e essai : ça passe
        return dlg.result()

    monkeypatch.setattr(operations.TxDialog, "exec", remplir_et_enregistrer)
    vue.add_tx()

    assert constats == {"ouverte": True, "libelle": "BOULANGERIE",
                        "en_base": 0}
    assert avis and avis[0][0] == "Opération non enregistrée"
    assert "occupée" in avis[0][1]
    assert [t["libelle"] for t in db.list_tx()] == ["BOULANGERIE"]


def test_modification_qui_echoue_garde_la_fenetre_et_la_saisie(
        tmp_path, qapp, monkeypatch, avis):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx({"id": "t1", "date": "2026-06-01", "date_valeur": "2026-06-01",
                  "libelle": "AVANT", "libelle_op": "AVANT", "reference": "",
                  "type": "", "categorie": "Divers", "sous_cat": "", "info": "",
                  "montant": -10.0, "pointee": 0})
    vue = operations.OperationsView(db)
    vue.reload_from_db()
    monkeypatch.setattr(vue, "selected_tx_id", lambda: "t1")
    _panne_puis_reprise(monkeypatch, db, "modifier_avec_liee")
    constats = {}

    def modifier_et_enregistrer(dlg):
        dlg.libelle.setText("APRES")
        dlg._validate_and_accept()
        constats["ouverte"] = dlg.result() != QDialog.Accepted
        constats["libelle"] = dlg.libelle.text()
        constats["en_base"] = db.list_tx()[0]["libelle"]
        dlg._validate_and_accept()
        return dlg.result()

    monkeypatch.setattr(operations.TxDialog, "exec", modifier_et_enregistrer)
    vue.edit_selected()

    assert constats == {"ouverte": True, "libelle": "APRES",
                        "en_base": "AVANT"}
    assert avis[0][0] == "Opération non enregistrée"
    assert db.list_tx()[0]["libelle"] == "APRES"


def test_virement_qui_echoue_garde_la_fenetre_et_la_saisie(
        tmp_path, qapp, monkeypatch, avis):
    db = Database(str(tmp_path / "t.db"))
    courant = db.compte_id
    epargne = db.add_compte("Épargne", 0.0, "2026-01-01")
    vue = operations.OperationsView(db)
    _panne_puis_reprise(monkeypatch, db, "creer_virement")
    constats = {}

    def remplir_et_enregistrer(dlg):
        dlg.montant.setValue(100.0)
        dlg.accept()
        constats["ouverte"] = dlg.result() != QDialog.Accepted
        constats["montant"] = dlg.montant.value()
        constats["en_base"] = db.nb_operations(courant)
        dlg.accept()
        return dlg.result()

    monkeypatch.setattr(operations.VirementDialog, "exec",
                        remplir_et_enregistrer)
    vue.ajouter_virement()

    assert constats == {"ouverte": True, "montant": 100.0, "en_base": 0}
    assert avis[0][0] == "Opération non enregistrée"
    assert db.nb_operations(courant) == db.nb_operations(epargne) == 1


def test_regle_en_echec_n_est_pas_annoncee_comme_un_succes(
        tmp_path, qapp, monkeypatch, avis):
    db = Database(str(tmp_path / "t.db"))
    vue = operations.OperationsView(db)

    def panne(*a, **k):
        raise BASE_OCCUPEE

    monkeypatch.setattr(db, "insert_rule", panne)

    def remplir_et_enregistrer(dlg):
        dlg.libelle.setText("BOULANGERIE")
        dlg.montant.setValue(12.0)
        dlg.cat.setCurrentText("Alimentation")
        dlg.create_rule.setChecked(True)
        dlg._validate_and_accept()
        return dlg.result()

    monkeypatch.setattr(operations.TxDialog, "exec", remplir_et_enregistrer)
    vue.add_tx()          # sans planter malgré l'échec de la règle

    # L'opération est enregistrée ; l'échec de la règle est dit en clair.
    assert [t["libelle"] for t in db.list_tx()] == ["BOULANGERIE"]
    assert [t for t, _ in avis] == ["Règle non créée"]
    assert "L'opération est bien enregistrée" in avis[0][1]


# ── T04 : un montant infini ou « pas-un-nombre » est refusé ─────────

from comptesbudget.csv_import import import_csv_text, lire_montant  # noqa: E402
from comptesbudget.ofx_import import parse_montant_ofx  # noqa: E402


def test_un_montant_demesure_est_illisible():
    assert lire_montant("9" * 400) is None        # deviendrait l'infini
    assert lire_montant("-1.234,50") == -1234.5   # le reste ne change pas


def test_import_csv_ecarte_la_ligne_au_montant_demesure(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    texte = ("Date;Libelle;Montant\n"
             "10/01/2026;ACHAT ORDINAIRE;-20,00\n"
             f"11/01/2026;MONTANT ABIME;{'9' * 400}\n")
    resultat = import_csv_text(texte, db)
    assert resultat.illisibles == 1
    montants = [t["montant"] for t in db.list_tx_all()]
    assert montants == [-20.0]


@pytest.mark.parametrize("texte", ["inf", "-inf", "nan", "1e400"])
def test_ofx_refuse_un_montant_non_fini(texte):
    assert parse_montant_ofx(texte) is None


def test_ofx_lit_toujours_les_montants_ordinaires():
    assert parse_montant_ofx("-34.99") == -34.99
    assert parse_montant_ofx("+52,51") == 52.51


# ── T02 : une opération rattachée à un compte inconnu est refusée ───

from comptesbudget.sync import verifier_export  # noqa: E402


def _export_avec_operation(db, compte_id):
    db.insert_tx({"id": "t1", "date": "2026-06-01", "date_valeur": "2026-06-01",
                  "libelle": "ACHAT", "libelle_op": "ACHAT", "reference": "",
                  "type": "", "categorie": "Divers", "sous_cat": "", "info": "",
                  "montant": -20.0, "pointee": 0})
    data = db_snapshot(db)
    data["transactions"][0]["compte_id"] = compte_id
    data["transactions"][0]["updated_at"] = "2099-01-01T00:00:00"
    return data


def test_fusion_refuse_une_operation_d_un_compte_inconnu(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    data = _export_avec_operation(db, "compte-absent-fictif")

    with pytest.raises(ValueError, match="compte inconnu"):
        merge_remote_into_db(db, data)
    # Rien n'a bougé : l'opération reste visible, sur son compte.
    assert [t["libelle"] for t in db.list_tx()] == ["ACHAT"]


def test_verification_nomme_le_compte_inconnu(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    data = _export_avec_operation(db, "compte-absent-fictif")
    raison = verifier_export(data, {c["id"] for c in db.list_comptes()})
    assert raison and "compte inconnu" in raison


def test_fusion_refuse_une_recurrence_ou_un_budget_d_un_compte_inconnu(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    data = db_snapshot(db)
    data["recurring"] = [{"id": "r1", "libelle": "LOYER", "montant": -500.0,
                          "categorie": "Logement", "sous_cat": "", "type": "",
                          "frequency": "monthly", "day_of_month": 5,
                          "start_date": "2026-01-01", "end_date": None,
                          "actif": 1, "compte_id": "compte-absent-fictif"}]
    assert "compte inconnu" in verifier_export(data, set())
    data = db_snapshot(db)
    data["budgets_par_compte"] = {"compte-absent-fictif": {"Loisirs": 50.0}}
    assert "compte inconnu" in verifier_export(data, set())


def test_fusion_accepte_un_compte_qui_existe_ici(tmp_path):
    # Compte absent de la liste du fichier, mais présent dans cette base.
    db = Database(str(tmp_path / "t.db"))
    data = _export_avec_operation(db, db.compte_id)
    data["comptes"] = []
    assert verifier_export(data, {c["id"] for c in db.list_comptes()}) is None


def test_ancien_export_sans_compte_reste_accepte(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    data = _export_avec_operation(db, None)
    data.pop("comptes")
    for t in data["transactions"]:
        t.pop("compte_id", None)
    assert verifier_export(data, {c["id"] for c in db.list_comptes()}) is None
    merge_remote_into_db(db, data)
    assert len(db.list_tx()) == 1


# ── U01 : « Mémoriser » et « Opération récurrente » partout pareils ──
#
# Depuis Opérations, ces deux cases créaient une règle et une récurrence.
# Depuis Catégories ou la Recherche globale, l'opération était modifiée mais
# les deux demandes étaient ignorées, sans un mot.

from PySide6.QtCore import Qt  # noqa: E402


def _base_une_operation(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx({"id": "t1", "date": "2026-06-01", "date_valeur": "2026-06-01",
                  "libelle": "BOULANGERIE", "libelle_op": "BOULANGERIE",
                  "reference": "", "type": "", "categorie": "Divers",
                  "sous_cat": "", "info": "", "montant": -12.0, "pointee": 0})
    return db


def _modifier_depuis(ecran, db, monkeypatch):
    """Ouvre la modification de l'opération depuis l'écran demandé."""
    if ecran == "Opérations":
        vue = operations.OperationsView(db)
        vue.reload_from_db()
        monkeypatch.setattr(vue, "selected_tx_id", lambda: "t1")
        vue.edit_selected()
    elif ecran == "Catégories":
        from comptesbudget.ui.views.categories import CategoriesView
        vue = CategoriesView(db)
        vue.refresh()
        ligne = next(r for r in range(vue.cats_model.rowCount())
                     if vue.cats_model.item(r, 0).data(Qt.UserRole) == "Divers")
        vue._on_cat_clicked(vue.cats_model.index(ligne, 0))
        vue._edit_tx(vue.tx_model.index(0, 0))
    else:
        from comptesbudget.ui.search import GlobalSearchDialog
        recherche = GlobalSearchDialog(None, db)
        recherche._search()
        recherche._edit_tx(recherche.model.index(0, 0))


@pytest.mark.parametrize("ecran", ["Opérations", "Catégories", "Recherche"])
def test_regle_et_recurrence_creees_depuis_chaque_ecran(
        tmp_path, qapp, monkeypatch, avis, ecran):
    db = _base_une_operation(tmp_path)

    def cocher_et_enregistrer(dlg):
        dlg.cat.setCurrentText("Alimentation")
        dlg.create_rule.setChecked(True)
        dlg.create_recurring.setChecked(True)
        dlg._validate_and_accept()
        return dlg.result()

    monkeypatch.setattr(dialogs.TxDialog, "exec", cocher_et_enregistrer)
    _modifier_depuis(ecran, db, monkeypatch)

    assert db.list_tx_all()[0]["categorie"] == "Alimentation"
    assert [(r["pattern"], r["categorie"]) for r in db.list_rules()] == [
        ("BOULANGERIE", "Alimentation")]
    assert [r["libelle"] for r in db.list_recurring_all()] == ["BOULANGERIE"]


# ── U07 : les liens des bandeaux du Bilan s'activent au clavier ─────

ALERTES_DU_BILAN = ["budget_alert", "solde_depart_alert", "hors_solde_alert",
                    "sauvegarde_alert"]


@pytest.mark.parametrize("nom", ALERTES_DU_BILAN)
def test_lien_du_bilan_accessible_au_clavier(tmp_path, qapp, nom):
    from comptesbudget.ui.views.bilan import BilanView
    vue = BilanView(Database(str(tmp_path / "t.db")))
    alerte = getattr(vue, nom)
    # On y arrive par Tab (sans focus, rien ne s'atteint au clavier)…
    assert alerte.focusPolicy() & Qt.TabFocus
    # … et le lien s'active au clavier, pas seulement à la souris.
    drapeaux = alerte.textInteractionFlags()
    assert drapeaux & Qt.LinksAccessibleByKeyboard
    assert drapeaux & Qt.LinksAccessibleByMouse


def test_arrivee_par_tab_selectionne_le_lien_et_entree_l_active(tmp_path, qapp):
    """Arrivée sur le bandeau par Tab : le lien se met aussitôt en
    surbrillance (avant, un premier Tab s'y arrêtait sans rien montrer),
    puis Entrée lance la sauvegarde. L'arrivée du focus est envoyée
    directement : sous les tests, Windows n'active pas la fenêtre.
    WA_DontShowOnScreen : la fenêtre existe sans paraître à l'écran."""
    from PySide6.QtCore import QEvent
    from PySide6.QtGui import QFocusEvent
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    from comptesbudget.ui.views.bilan import BilanView
    vue = BilanView(Database(str(tmp_path / "t.db")))
    alerte = vue.sauvegarde_alert
    alerte.setText("Dernière sauvegarde externe il y a 40 jours. "
                   "<a href='#'>Faire une sauvegarde externe</a>.")
    alerte.setParent(None)
    alerte.setAttribute(Qt.WA_DontShowOnScreen)
    alerte.resize(600, 60)
    alerte.show()
    qapp.processEvents()
    avant = alerte.grab().toImage()

    QApplication.sendEvent(alerte, QFocusEvent(QEvent.FocusIn,
                                               Qt.TabFocusReason))
    qapp.processEvents()
    assert alerte.grab().toImage() != avant      # surbrillance visible

    recu = []
    vue.sauvegarde_demandee.connect(lambda: recu.append(1))
    QTest.keyClick(alerte, Qt.Key_Return)
    assert recu == [1]
    alerte.close()


# ── U02 : Recherche globale honnête sur sa limite, modifiable au clavier ──

def _base_nombreuses(tmp_path, n):
    db = Database(str(tmp_path / "t.db"))
    with db.batch():
        for i in range(n):
            jour = f"2026-{1 + i % 12:02d}-{1 + i % 28:02d}"
            db.insert_tx({"id": f"t{i}", "date": jour, "date_valeur": jour,
                          "libelle": f"ACHAT {i}", "libelle_op": f"ACHAT {i}",
                          "reference": "", "type": "", "categorie": "Divers",
                          "sous_cat": "", "info": "", "montant": -1.0,
                          "pointee": 0})
    return db


def test_recherche_vide_annonce_les_500_affichees(tmp_path, qapp):
    from comptesbudget.ui.search import GlobalSearchDialog
    dlg = GlobalSearchDialog(None, _base_nombreuses(tmp_path, 501))
    assert dlg.model.rowCount() == 500
    texte = dlg.lbl.text()
    assert "501" in texte and "500 plus récentes" in texte


def test_recherche_limitee_dit_que_le_tri_ne_porte_que_sur_elles(tmp_path, qapp):
    from comptesbudget.ui.search import GlobalSearchDialog
    dlg = GlobalSearchDialog(None, _base_nombreuses(tmp_path, 501))
    dlg.edit.setText("ACHAT")
    texte = dlg.lbl.text()
    assert "500 plus récentes" in texte and "tri" in texte


def test_petite_recherche_ne_parle_pas_de_limite(tmp_path, qapp):
    from comptesbudget.ui.search import GlobalSearchDialog
    dlg = GlobalSearchDialog(None, _base_nombreuses(tmp_path, 3))
    assert "500" not in dlg.lbl.text()


def _ouvertures(monkeypatch):
    """Compte les ouvertures de la fenêtre de modification."""
    ouvertes = []

    def ouvrir(dlg):
        ouvertes.append(dlg.libelle.text())
        return 0                      # fermée sans enregistrer
    monkeypatch.setattr(dialogs.TxDialog, "exec", ouvrir)
    return ouvertes


def test_entree_sur_la_liste_ouvre_la_modification(tmp_path, qapp, monkeypatch):
    from PySide6.QtTest import QTest
    from comptesbudget.ui.search import GlobalSearchDialog
    dlg = GlobalSearchDialog(None, _base_une_operation(tmp_path))
    ouvertes = _ouvertures(monkeypatch)
    dlg.table.setCurrentIndex(dlg.model.index(0, 0))
    QTest.keyClick(dlg.table, Qt.Key_Return)
    assert ouvertes == ["BOULANGERIE"]


def test_bouton_modifier_ouvre_la_ligne_choisie(tmp_path, qapp, monkeypatch):
    from comptesbudget.ui.search import GlobalSearchDialog
    dlg = GlobalSearchDialog(None, _base_une_operation(tmp_path))
    ouvertes = _ouvertures(monkeypatch)
    assert not dlg.b_modifier.isEnabled()        # rien de choisi
    dlg.table.setCurrentIndex(dlg.model.index(0, 0))
    assert dlg.b_modifier.isEnabled()
    dlg.b_modifier.click()
    assert ouvertes == ["BOULANGERIE"]


# ── T08 : ne pas refaire deux fois le même travail ──────────────────

def test_preparer_un_classement_en_masse_reste_rapide(tmp_path, qapp, monkeypatch):
    """6 000 opérations choisies : l'ensemble des identifiants était refait
    pour chacune (36 millions d'insertions). Il est fait une seule fois."""
    import time
    db = Database(str(tmp_path / "t.db"))
    vue = operations.OperationsView(db)
    vue.transactions = [{"id": f"t{i}", "categorie": "Divers", "sous_cat": ""}
                        for i in range(6000)]
    ids = [t["id"] for t in vue.transactions]
    monkeypatch.setattr(vue, "selected_tx_ids", lambda: ids)
    monkeypatch.setattr(operations.CategorieEnMasseDialog, "exec",
                        lambda self: QDialog.Rejected)
    debut = time.perf_counter()
    vue.recategoriser_selection()
    assert time.perf_counter() - debut < 1.0


def _fenetre_avec_une_prevue(tmp_path, monkeypatch):
    from comptesbudget.ui.main_window import MainWindow
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx({"id": "t1", "date": date_du_jour(), "date_valeur": date_du_jour(),
                  "libelle": "LOYER", "libelle_op": "LOYER", "reference": "",
                  "type": "", "categorie": "Logement", "sous_cat": "",
                  "info": "", "montant": -500.0, "pointee": 0, "prevue": 1})
    monkeypatch.setattr(MainWindow, "_premier_lancement", lambda self: None)
    fenetre = MainWindow(db)
    vue = fenetre.ops_view
    vue.reload_from_db()
    # On compte les reconstructions du tableau : avant, un pointage le
    # reconstruisait, puis la fenêtre principale relisait la base et le
    # reconstruisait encore.
    reconstructions = []
    vrai = vue.refresh
    monkeypatch.setattr(vue, "refresh",
                        lambda: (reconstructions.append(1), vrai())[1])
    return fenetre, vue, reconstructions


def date_du_jour():
    from datetime import date
    return date.today().isoformat()


def test_pointer_par_la_colonne_ne_reconstruit_qu_une_fois(tmp_path, qapp, monkeypatch):
    fenetre, vue, rechargements = _fenetre_avec_une_prevue(tmp_path, monkeypatch)
    ligne = next(r for r in range(vue.model.rowCount())
                 if vue.model.item(r, 0).data(Qt.UserRole) == "t1")
    vue.handle_click(vue.model.index(ligne, 0))
    assert len(rechargements) == 1
    # Pointer confirme l'échéance prévue : l'écran le montre tout de suite.
    t = next(t for t in vue.transactions if t["id"] == "t1")
    assert (t["pointee"], t["prevue"]) == (1, 0)


def test_pointer_la_selection_ne_reconstruit_qu_une_fois(tmp_path, qapp, monkeypatch):
    fenetre, vue, rechargements = _fenetre_avec_une_prevue(tmp_path, monkeypatch)
    monkeypatch.setattr(vue, "selected_tx_ids", lambda: ["t1"])
    vue.pointer_selection(True)
    assert len(rechargements) == 1
    t = next(t for t in vue.transactions if t["id"] == "t1")
    assert (t["pointee"], t["prevue"]) == (1, 0)


def test_les_autres_vues_suivent_toujours_le_pointage(tmp_path, qapp, monkeypatch):
    fenetre, vue, _ = _fenetre_avec_une_prevue(tmp_path, monkeypatch)
    rafraichies = []
    monkeypatch.setattr(fenetre.bilan_view, "refresh",
                        lambda: rafraichies.append("bilan"))
    monkeypatch.setattr(vue, "selected_tx_ids", lambda: ["t1"])
    vue.pointer_selection(True)
    assert rafraichies == ["bilan"]


# ── U03 : « Ajouter un budget… » distinct de « Modifier le budget… » ─

def _vue_budget_avec_une_ligne(tmp_path, monkeypatch):
    from comptesbudget.ui.views import budget
    db = Database(str(tmp_path / "t.db"))
    db.set_budget("Alimentation", 300.0)
    vue = budget.BudgetView(db)
    vue.refresh()
    questions = []
    monkeypatch.setattr(
        budget, "demander_choix",
        lambda *a, **k: questions.append("catégorie") or ("Transports", True))
    monkeypatch.setattr(budget, "demander_montant",
                        lambda *a, **k: (150.0, True))
    return db, vue, questions


def test_ajouter_un_budget_meme_avec_une_ligne_choisie(tmp_path, qapp, monkeypatch):
    """Avant, avec une ligne choisie, le seul bouton modifiait cette ligne :
    pour une autre catégorie, il fallait d'abord cliquer dans le vide."""
    db, vue, questions = _vue_budget_avec_une_ligne(tmp_path, monkeypatch)
    vue.table.setCurrentIndex(vue.model.index(0, 0))      # Alimentation
    vue.btn_ajouter.click()
    assert questions == ["catégorie"]
    assert db.list_budgets() == {"Alimentation": 300.0, "Transports": 150.0}


def test_modifier_porte_sur_la_ligne_choisie(tmp_path, qapp, monkeypatch):
    db, vue, questions = _vue_budget_avec_une_ligne(tmp_path, monkeypatch)
    assert not vue.btn_edit.isEnabled()                    # rien de choisi
    vue.table.setCurrentIndex(vue.model.index(0, 0))
    assert vue.btn_edit.isEnabled()
    vue.btn_edit.click()
    assert questions == []                                 # pas de question
    assert db.list_budgets() == {"Alimentation": 150.0}
