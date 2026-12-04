"""Ventilation d'une opération en plusieurs catégories (branche d'essai).

Modèle choisi par l'auteur le 20-11-2026 : l'opération « mère » garde son montant
total, sa date et son pointage ; ses parts vivent dans une table à part,
`parts_operation`. Les montants des tests sont inventés et ronds.
"""
import sqlite3

import pytest
from PySide6.QtCore import Qt

from comptesbudget.database import Database


def _tx(**kw):
    base = {
        "id": "tx1", "date": "2026-06-10", "date_valeur": "2026-06-10",
        "libelle": "SUPERMARCHE", "libelle_op": "SUPERMARCHE", "reference": "",
        "type": "", "categorie": "Alimentation", "sous_cat": "", "info": "",
        "montant": -100.0, "pointee": 0,
    }
    base.update(kw)
    return base


def _parts_70_30():
    return [
        {"categorie": "Alimentation", "sous_cat": "", "montant": -70.0},
        {"categorie": "Maison", "sous_cat": "Entretien", "montant": -30.0},
    ]


# ── La table et sa migration ────────────────────────────────────────

def test_base_neuve_a_la_table_des_parts(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    tables = {r[0] for r in db.conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert "parts_operation" in tables


def test_base_ancienne_recoit_la_table_sans_rien_perdre(tmp_path):
    """Une base d'avant la ventilation s'ouvre : la table des parts est
    ajoutée, les opérations restent identiques, aucune n'est ventilée."""
    chemin = str(tmp_path / "ancienne.db")
    conn = sqlite3.connect(chemin)
    conn.executescript("""
        CREATE TABLE transactions (
            id TEXT PRIMARY KEY, date TEXT NOT NULL, date_valeur TEXT,
            libelle TEXT NOT NULL DEFAULT '', libelle_op TEXT NOT NULL DEFAULT '',
            reference TEXT NOT NULL DEFAULT '', type TEXT NOT NULL DEFAULT '',
            categorie TEXT NOT NULL DEFAULT 'Non classé',
            sous_cat TEXT NOT NULL DEFAULT '', info TEXT NOT NULL DEFAULT '',
            montant REAL NOT NULL, pointee INTEGER NOT NULL DEFAULT 0);
        INSERT INTO transactions (id, date, libelle, categorie, montant, pointee)
            VALUES ('vieux-1', '2026-01-15', 'ANCIENNE', 'Loisirs', -40.0, 1);
    """)
    conn.commit()
    conn.close()

    db = Database(chemin)
    lignes = [dict(t) for t in db.list_tx()]
    assert len(lignes) == 1
    assert lignes[0]["categorie"] == "Loisirs"
    assert lignes[0]["montant"] == -40.0
    assert db.parts_de("vieux-1") == []          # rien n'est ventilé


def test_rouvrir_deux_fois_ne_casse_rien(tmp_path):
    chemin = str(tmp_path / "t.db")
    db = Database(chemin)
    db.insert_tx(_tx())
    db.enregistrer_parts("tx1", _parts_70_30())
    db.conn.close()
    db2 = Database(chemin)                       # la migration ne se rejoue pas
    assert len(db2.parts_de("tx1")) == 2


# ── Écrire et relire les parts ──────────────────────────────────────

def test_enregistrer_puis_relire_les_parts_dans_l_ordre(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.enregistrer_parts("tx1", _parts_70_30())
    parts = db.parts_de("tx1")
    assert [p["categorie"] for p in parts] == ["Alimentation", "Maison"]
    assert [p["montant"] for p in parts] == [-70.0, -30.0]
    assert parts[1]["sous_cat"] == "Entretien"
    # L'opération mère n'a pas bougé : montant total et catégorie d'origine.
    mere = dict(list(db.list_tx())[0])
    assert mere["montant"] == -100.0
    assert mere["categorie"] == "Alimentation"


def test_reenregistrer_remplace_les_anciennes_parts(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.enregistrer_parts("tx1", _parts_70_30())
    db.enregistrer_parts("tx1", [
        {"categorie": "Alimentation", "sous_cat": "", "montant": -50.0},
        {"categorie": "Santé", "sous_cat": "", "montant": -50.0},
    ])
    assert [p["categorie"] for p in db.parts_de("tx1")] == ["Alimentation", "Santé"]


def test_liste_vide_annule_la_ventilation(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.enregistrer_parts("tx1", _parts_70_30())
    db.enregistrer_parts("tx1", [])
    assert db.parts_de("tx1") == []


def test_est_ventilee(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.insert_tx(_tx(id="tx2"))
    db.enregistrer_parts("tx1", _parts_70_30())
    assert db.ids_ventilees() == {"tx1"}


# ── Garde-fous ──────────────────────────────────────────────────────

def test_somme_differente_du_montant_refusee(tmp_path):
    """Piège n° 1 de l'état des lieux : la somme des parts doit toujours
    égaler le montant de l'opération, au centime près. Rien n'est écrit."""
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    with pytest.raises(ValueError):
        db.enregistrer_parts("tx1", [
            {"categorie": "Alimentation", "sous_cat": "", "montant": -70.0},
            {"categorie": "Maison", "sous_cat": "", "montant": -20.0},
        ])
    assert db.parts_de("tx1") == []


def test_somme_juste_malgre_les_arrondis(tmp_path):
    """0,1 + 0,2 ne fait pas exactement 0,3 pour l'ordinateur : la
    comparaison se fait en centimes."""
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx(montant=-0.3))
    db.enregistrer_parts("tx1", [
        {"categorie": "A", "sous_cat": "", "montant": -0.1},
        {"categorie": "B", "sous_cat": "", "montant": -0.2},
    ])
    assert len(db.parts_de("tx1")) == 2


def test_une_seule_part_refusee(tmp_path):
    """Une « ventilation » en une seule part n'en est pas une : on change
    simplement la catégorie de l'opération."""
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    with pytest.raises(ValueError):
        db.enregistrer_parts("tx1", [
            {"categorie": "Alimentation", "sous_cat": "", "montant": -100.0}])


def test_operation_inconnue_refusee(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    with pytest.raises(ValueError):
        db.enregistrer_parts("absente", _parts_70_30())


# ── Suppression ─────────────────────────────────────────────────────

def test_supprimer_l_operation_supprime_ses_parts(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.enregistrer_parts("tx1", _parts_70_30())
    db.delete_tx("tx1")
    reste = db.conn.execute("SELECT COUNT(*) FROM parts_operation").fetchone()[0]
    assert reste == 0


def test_remplacer_l_operation_garde_ses_parts(tmp_path):
    """« Annuler » une suppression réécrit l'opération par INSERT OR REPLACE :
    les parts d'une autre opération remise ainsi ne doivent pas disparaître
    (c'est pourquoi la table n'a pas de suppression en cascade)."""
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.enregistrer_parts("tx1", _parts_70_30())
    ligne = dict(list(db.list_tx())[0])
    db.restaurer_tx([ligne])                     # réécriture de la même ligne
    assert len(db.parts_de("tx1")) == 2


# ── Les calculs par catégorie voient les parts ──────────────────────

def test_deplier_remplace_la_mere_par_ses_parts(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.insert_tx(_tx(id="tx2", libelle="CINEMA", categorie="Loisirs",
                     montant=-20.0))
    db.enregistrer_parts("tx1", _parts_70_30())
    lignes = db.list_tx_deplie()
    assert len(lignes) == 3
    assert sorted((l["categorie"], l["montant"]) for l in lignes) == [
        ("Alimentation", -70.0), ("Loisirs", -20.0), ("Maison", -30.0)]
    # Chaque part garde la date, le libellé et l'identifiant de sa mère
    # (un double-clic ouvre l'opération entière) ; elle sait qu'elle est une part.
    maison = next(l for l in lignes if l["categorie"] == "Maison")
    assert maison["id"] == "tx1"
    assert maison["date"] == "2026-06-10"
    assert maison["libelle"] == "SUPERMARCHE"
    assert maison["sous_cat"] == "Entretien"
    assert maison["part_de"] == "tx1"
    cinema = next(l for l in lignes if l["categorie"] == "Loisirs")
    assert "part_de" not in cinema


def test_deplier_garde_le_total(tmp_path):
    """Le total reste celui du relevé : un solde calculé sur la liste
    dépliée ne bouge pas."""
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.enregistrer_parts("tx1", _parts_70_30())
    total = sum(l["montant"] for l in db.list_tx_deplie())
    assert round(total, 2) == -100.0


def test_depense_par_categorie_compte_les_parts(tmp_path):
    from comptesbudget.utils import (depense_nette_par_categorie,
                                     revenus_et_depenses_nets)
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.insert_tx(_tx(id="sal", libelle="SALAIRE", categorie="Revenus",
                     montant=1000.0))
    db.enregistrer_parts("tx1", _parts_70_30())
    lignes = db.list_tx_deplie()
    assert depense_nette_par_categorie(lignes) == {
        "Alimentation": 70.0, "Maison": 30.0}
    assert revenus_et_depenses_nets(lignes) == (1000.0, -100.0)


def test_part_en_transaction_exclue_refusee(tmp_path):
    """Exclure retire une opération du solde : cela vaut pour l'opération
    entière, jamais pour une part."""
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    with pytest.raises(ValueError):
        db.enregistrer_parts("tx1", [
            {"categorie": "Alimentation", "sous_cat": "", "montant": -70.0},
            {"categorie": "Transaction exclue", "sous_cat": "", "montant": -30.0},
        ])


def test_rapport_mensuel_ventile(tmp_path):
    """Le rapport du mois range le ticket dans ses deux catégories."""
    from comptesbudget.ui.report import build_monthly_report_html
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.enregistrer_parts("tx1", _parts_70_30())
    html = build_monthly_report_html(db, "2026-06")
    assert "Maison" in html


# ── Les écrans, comme l'utilisateur les voit ────────────────────────────────

def _base_ventilee(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.enregistrer_parts("tx1", _parts_70_30())
    return db


def test_onglet_budget_ventile(qapp, tmp_path):
    from comptesbudget.ui.views.budget import BudgetView
    db = _base_ventilee(tmp_path)
    b = BudgetView(db)
    b.period = "2026-06"
    b.refresh()
    lignes = {b.model.item(i, 0).text(): b.model.item(i, 2).text()
              for i in range(b.model.rowCount())}
    assert "70" in lignes["Alimentation"]
    assert "30" in lignes["Maison"]


def test_onglet_categories_ventile(qapp, tmp_path):
    from PySide6.QtCore import Qt
    from comptesbudget.ui.models import SORT_ROLE
    from comptesbudget.ui.views.categories import CategoriesView
    db = _base_ventilee(tmp_path)
    v = CategoriesView(db)
    v.period = "2026-06"
    v.refresh()
    totaux = {v.cats_model.item(i, 0).data(Qt.UserRole):
              v.cats_model.item(i, 2).data(SORT_ROLE)
              for i in range(v.cats_model.rowCount())}
    assert totaux == {"Alimentation": -70.0, "Maison": -30.0}


def test_bilan_alerte_budget_sur_une_part(qapp, tmp_path):
    """Budget Maison de 20 € : la part de 30 € le dépasse, le bandeau le dit.
    La tuile du nombre d'opérations, elle, compte toujours un seul ticket."""
    from comptesbudget.ui.views.bilan import BilanView
    db = _base_ventilee(tmp_path)
    db.set_budget("Maison", 20.0)
    v = BilanView(db)
    v.period = "2026-06"
    v.refresh()
    assert v.budget_alert.isVisibleTo(v)
    assert "Maison" in v.budget_alert.text()


# ── La fenêtre « Ventiler l'opération » ─────────────────────────────

def _fenetre(qapp, tx=None, parts=None):
    from comptesbudget.ui.dialogs import VentilationDialog
    tx = tx or _tx()
    return VentilationDialog(None, tx, parts or [],
                             ["Alimentation", "Maison", "Santé"], [tx])


def test_fenetre_neuve_deux_parts_la_premiere_prend_tout(qapp):
    dlg = _fenetre(qapp)
    assert len(dlg.lignes) == 2
    assert dlg.lignes[0].cat.currentText() == "Alimentation"
    assert dlg.lignes[0].montant.value() == 100.0
    assert dlg.lignes[0].montant.isReadOnly()      # calculée : le reste
    assert dlg.lignes[1].cat.currentText() == ""
    assert not dlg.btn_ok.isEnabled()              # une catégorie manque


def test_la_premiere_part_suit_les_autres(qapp):
    dlg = _fenetre(qapp)
    dlg.lignes[1].cat.setCurrentText("Maison")
    dlg.lignes[1].sous_cat.setCurrentText("Entretien")
    dlg.lignes[1].montant.setValue(30.0)
    assert dlg.lignes[0].montant.value() == 70.0
    assert dlg.btn_ok.isEnabled()
    assert dlg.values() == [
        {"categorie": "Alimentation", "sous_cat": "", "montant": -70.0},
        {"categorie": "Maison", "sous_cat": "Entretien", "montant": -30.0},
    ]


def test_parts_trop_grosses_refusees(qapp):
    dlg = _fenetre(qapp)
    dlg.lignes[1].cat.setCurrentText("Maison")
    dlg.lignes[1].montant.setValue(120.0)
    assert not dlg.btn_ok.isEnabled()
    assert "dépassent" in dlg.lbl_reste.text()


def test_part_a_zero_refusee(qapp):
    dlg = _fenetre(qapp)
    dlg.lignes[1].cat.setCurrentText("Maison")
    assert not dlg.btn_ok.isEnabled()              # 0 € : pas une part


def test_ajouter_et_retirer_une_part(qapp):
    dlg = _fenetre(qapp)
    dlg.btn_ajouter.click()
    assert len(dlg.lignes) == 3
    dlg.lignes[1].cat.setCurrentText("Maison")
    dlg.lignes[1].montant.setValue(30.0)
    dlg.lignes[2].cat.setCurrentText("Santé")
    dlg.lignes[2].montant.setValue(20.0)
    assert dlg.lignes[0].montant.value() == 50.0
    dlg.lignes[2].btn_retirer.click()
    assert len(dlg.lignes) == 2
    assert dlg.lignes[0].montant.value() == 70.0


def test_deux_parts_minimum_pas_de_retrait(qapp):
    dlg = _fenetre(qapp)
    assert not dlg.lignes[1].btn_retirer.isEnabled()


def test_fenetre_reprend_les_parts_existantes(qapp):
    parts = [dict(p, tx_id="tx1", rang=i) for i, p in enumerate(_parts_70_30())]
    dlg = _fenetre(qapp, parts=parts)
    assert [l.cat.currentText() for l in dlg.lignes] == ["Alimentation", "Maison"]
    assert dlg.lignes[1].montant.value() == 30.0
    assert dlg.lignes[1].sous_cat.currentText() == "Entretien"
    assert dlg.btn_ne_plus_ventiler.isVisible() or not dlg.btn_ne_plus_ventiler.isHidden()


def test_ne_plus_ventiler_rend_une_liste_vide(qapp, monkeypatch):
    import comptesbudget.ui.dialogs as dialogs
    monkeypatch.setattr(dialogs, "confirmer", lambda *a, **k: True)
    parts = [dict(p, tx_id="tx1", rang=i) for i, p in enumerate(_parts_70_30())]
    dlg = _fenetre(qapp, parts=parts)
    recu = []
    dlg.enregistreur = recu.append
    dlg.btn_ne_plus_ventiler.click()
    assert recu == [[]]


def test_operation_neuve_sans_bouton_ne_plus_ventiler(qapp):
    dlg = _fenetre(qapp)
    assert dlg.btn_ne_plus_ventiler.isHidden()


def test_credit_ventile_en_positif(qapp):
    dlg = _fenetre(qapp, tx=_tx(montant=50.0, categorie="Remboursements"))
    dlg.lignes[1].cat.setCurrentText("Santé")
    dlg.lignes[1].montant.setValue(20.0)
    assert [p["montant"] for p in dlg.values()] == [30.0, 20.0]


def test_enregistrer_ecrit_dans_la_base(qapp, tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    dlg = _fenetre(qapp)
    dlg.enregistreur = lambda parts: db.enregistrer_parts("tx1", parts)
    dlg.lignes[1].cat.setCurrentText("Maison")
    dlg.lignes[1].montant.setValue(30.0)
    dlg.btn_ok.click()
    assert [p["montant"] for p in db.parts_de("tx1")] == [-70.0, -30.0]


def test_clic_droit_propose_ventiler(qapp, tmp_path):
    from comptesbudget.ui.views.operations import OperationsView
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    v = OperationsView(db)
    v.reload_from_db()
    v.table.selectRow(0)
    textes = [a.text() for a in v._construire_menu().actions()]
    assert any("Ventiler" in t for t in textes)


# ── La liste des Opérations montre la ventilation ───────────────────

def _vue_operations(db):
    from comptesbudget.ui.views.operations import OperationsView
    v = OperationsView(db)
    v.period = "all"
    v.reload_from_db()
    return v


def _ligne_de(v, tx_id):
    for i in range(v.model.rowCount()):
        if v.model.item(i, 0).data(Qt.UserRole) == tx_id:
            return i
    return None


def test_liste_affiche_les_categories_des_parts(qapp, tmp_path):
    db = _base_ventilee(tmp_path)
    db.insert_tx(_tx(id="tx2", libelle="CINEMA", categorie="Loisirs",
                     montant=-20.0))
    v = _vue_operations(db)
    i = _ligne_de(v, "tx1")
    cellule = v.model.item(i, 4)
    assert cellule.text() == "▸ ✂ 2 catégories"   # replié au départ
    assert cellule.icon().isNull()     # pas la pastille d'une seule catégorie
    bulle = cellule.toolTip()
    assert "Alimentation" in bulle and "70,00" in bulle
    assert "Maison — Entretien" in bulle and "30,00" in bulle
    # Une opération ordinaire ne change pas.
    assert v.model.item(_ligne_de(v, "tx2"), 4).text() == "Loisirs"


def test_filtre_categorie_trouve_l_operation_ventilee(qapp, tmp_path):
    db = _base_ventilee(tmp_path)
    db.insert_tx(_tx(id="tx2", libelle="CINEMA", categorie="Loisirs",
                     montant=-20.0))
    v = _vue_operations(db)
    choix = [v.cat_filter.itemText(i) for i in range(v.cat_filter.count())]
    assert "Maison" in choix           # catégorie présente seulement en part
    v.cat_filter.setCurrentText("Maison")
    v.refresh()
    assert v.model.rowCount() == 1
    assert _ligne_de(v, "tx1") == 0


# ── Traitements en masse : les parts ne sont ni oubliées ni écrasées ─
# Deux familles. Les RENOMMAGES (Recatégoriser, sous-catégories, nettoyage
# des noms) s'appliquent aussi aux parts. Les RECLASSEMENTS devinés ou en
# bloc (règles, Harmoniser, « Changer la catégorie ») laissent les
# opérations ventilées de côté : changer la mère n'aurait aucun effet visible.

def _base_deux(tmp_path):
    """tx1 ventilée (70 Alimentation / 30 Maison — Entretien), tx2 ordinaire,
    toutes deux à la pharmacie, non classées."""
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx(libelle="PHARMACIE", categorie="Non classé"))
    db.insert_tx(_tx(id="tx2", libelle="PHARMACIE", categorie="Non classé",
                     montant=-20.0))
    db.enregistrer_parts("tx1", _parts_70_30())
    return db


def _sans_boites(monkeypatch, *modules):
    """Neutralise les questions (réponse : oui) et les messages."""
    for m in modules:
        if hasattr(m, "confirmer"):
            monkeypatch.setattr(m, "confirmer", lambda *a, **k: True)
        if hasattr(m, "QMessageBox"):
            monkeypatch.setattr(m.QMessageBox, "information",
                                staticmethod(lambda *a, **k: None))


def test_deplier_donne_l_identifiant_de_la_part(tmp_path):
    db = _base_ventilee(tmp_path)
    parts = [l for l in db.list_tx_deplie() if l.get("part_de")]
    assert {l["part_id"] for l in parts} == {p["id"] for p in db.parts_de("tx1")}


def test_changer_classement_d_une_part(tmp_path):
    db = _base_ventilee(tmp_path)
    maison = next(l for l in db.list_tx_deplie() if l["categorie"] == "Maison")
    db.changer_classement(maison, {"categorie": "Logement", "sous_cat": "Ménage"})
    p = db.parts_de("tx1")[1]
    assert (p["categorie"], p["sous_cat"], p["montant"]) == ("Logement", "Ménage", -30.0)
    assert dict(list(db.list_tx())[0])["categorie"] == "Alimentation"   # mère intacte


def test_changer_classement_d_une_operation_ordinaire(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    ligne = db.list_tx_deplie()[0]
    db.changer_classement(ligne, {"categorie": "Santé"})
    assert dict(list(db.list_tx())[0])["categorie"] == "Santé"


def test_changer_classement_part_refuse_le_montant_et_l_exclusion(tmp_path):
    db = _base_ventilee(tmp_path)
    maison = next(l for l in db.list_tx_deplie() if l["categorie"] == "Maison")
    with pytest.raises(ValueError):
        db.changer_classement(maison, {"montant": -10.0})
    with pytest.raises(ValueError):
        db.changer_classement(maison, {"categorie": "Transaction exclue"})


def test_recategoriser_deplace_aussi_les_parts(qapp, tmp_path, monkeypatch):
    import comptesbudget.ui.views.categories as mod
    db = _base_ventilee(tmp_path)
    db.insert_tx(_tx(id="tx2", libelle="BRICO", categorie="Maison", montant=-15.0))
    _sans_boites(monkeypatch, mod)
    monkeypatch.setattr(mod, "demander_choix", lambda *a, **k: ("Logement", True))
    v = mod.CategoriesView(db)
    v.period = "2026-06"
    v.refresh()
    v.current_cat = "Maison"
    v._recategorize()
    assert db.parts_de("tx1")[1]["categorie"] == "Logement"
    tx2 = next(dict(t) for t in db.list_tx() if t["id"] == "tx2")
    assert tx2["categorie"] == "Logement"


def test_sous_categories_montrent_et_renomment_les_parts(qapp, tmp_path, monkeypatch):
    import comptesbudget.ui.views.subcategories as mod
    db = _base_ventilee(tmp_path)
    _sans_boites(monkeypatch, mod)
    v = mod.SubcategoriesView(db)
    v.refresh()
    assert ("Maison", "Entretien") in v._index      # la part est vue
    monkeypatch.setattr(v, "_selected_keys", lambda: [("Maison", "Entretien")])
    monkeypatch.setattr(mod, "demander_texte", lambda *a, **k: ("Ménage", True))
    v._rename_or_merge()
    assert db.parts_de("tx1")[1]["sous_cat"] == "Ménage"


def test_vider_une_sous_categorie_touche_les_parts(qapp, tmp_path, monkeypatch):
    import comptesbudget.ui.views.subcategories as mod
    db = _base_ventilee(tmp_path)
    _sans_boites(monkeypatch, mod)
    v = mod.SubcategoriesView(db)
    v.refresh()
    monkeypatch.setattr(v, "_selected_keys", lambda: [("Maison", "Entretien")])
    v._clear_subcat()
    assert db.parts_de("tx1")[1]["sous_cat"] == ""


def test_nettoyer_les_noms_de_categories_touche_les_parts(qapp, tmp_path):
    """« maison » est un ancien nom de « Logement - maison »."""
    from comptesbudget.ui.main_window import changements_de_nettoyage
    db = _base_ventilee(tmp_path)
    changements = changements_de_nettoyage(db.list_tx_deplie())
    assert [(fr, to) for _l, fr, to in changements] == [("Maison", "Logement - maison")]
    for ligne, _fr, to in changements:
        db.changer_classement(ligne, {"categorie": to})
    assert db.parts_de("tx1")[1]["categorie"] == "Logement - maison"


def test_harmoniser_laisse_les_ventilees(qapp, tmp_path, monkeypatch):
    import comptesbudget.ui.main_window as mw
    db = _base_deux(tmp_path)
    monkeypatch.setattr(mw, "suggest_category", lambda *a, **k: "Santé")
    ids = [t["id"] for t, _cat in mw.suggestions_harmonisation(db)]
    assert ids == ["tx2"]


def test_regles_auto_laissent_les_ventilees(qapp, tmp_path, monkeypatch):
    import comptesbudget.ui.views.rules_view as mod
    db = _base_deux(tmp_path)
    db.insert_rule({"id": "r1", "pattern": "pharmacie", "amount": None,
                    "categorie": "Santé", "sous_cat": "", "no_overwrite": 0,
                    "created_at": "2026-06-01", "sens": ""})
    messages = []
    monkeypatch.setattr(mod.QMessageBox, "information",
                        staticmethod(lambda *a, **k: messages.append(a[2])))
    mod.RulesView(db).apply_all()
    cats = {t["id"]: t["categorie"] for t in db.list_tx()}
    assert cats == {"tx1": "Non classé", "tx2": "Santé"}
    assert len(db.parts_de("tx1")) == 2
    assert "ventilée" in messages[-1]


def test_nouvelle_regle_ne_touche_pas_les_ventilees(qapp, tmp_path, monkeypatch):
    import comptesbudget.ui.suites_saisie as mod
    db = _base_deux(tmp_path)
    _sans_boites(monkeypatch, mod)
    v = {"_create_rule": True, "_rule": {"pattern": "pharmacie", "amount": None},
         "categorie": "Santé", "sous_cat": "", "montant": -20.0}
    mod.creer_regle(None, db, v)
    cats = {t["id"]: t["categorie"] for t in db.list_tx()}
    assert cats == {"tx1": "Non classé", "tx2": "Santé"}


def test_changer_la_categorie_d_une_selection_laisse_les_ventilees(
        qapp, tmp_path, monkeypatch):
    import comptesbudget.ui.views.operations as mod
    db = _base_deux(tmp_path)
    messages = []
    monkeypatch.setattr(mod.QMessageBox, "information",
                        staticmethod(lambda *a, **k: messages.append(a[2])))
    v = _vue_operations(db)
    v.appliquer_categorie(["tx1", "tx2"], "Santé", "")
    cats = {t["id"]: t["categorie"] for t in db.list_tx()}
    assert cats == {"tx1": "Non classé", "tx2": "Santé"}
    assert messages and "ventilée" in messages[-1]


# ── La Recherche globale montre aussi la ventilation ────────────────

def test_recherche_globale_affiche_les_parts(qapp, tmp_path):
    from comptesbudget.ui.search import GlobalSearchDialog
    db = _base_ventilee(tmp_path)
    dlg = GlobalSearchDialog(None, db)
    dlg.edit.setText("supermarche")
    dlg._search()
    cellule = dlg.model.item(0, 4)
    assert cellule.text() == "▸ ✂ 2 catégories"   # replié au départ
    assert "Maison — Entretien" in cellule.toolTip()


def test_recherche_globale_trouve_par_la_categorie_d_une_part(qapp, tmp_path):
    from comptesbudget.ui.search import GlobalSearchDialog
    db = _base_ventilee(tmp_path)
    dlg = GlobalSearchDialog(None, db)
    dlg.edit.setText("entretien")              # sous-catégorie d'une part
    dlg._search()
    assert dlg.model.rowCount() == 1


# ── Déplier / replier une opération ventilée d'un clic ──────────────
# Un clic sur « ▸ ✂ 2 catégories » montre les parts en lignes juste sous
# l'opération ; un second clic les cache. Les lignes des parts ne sont pas
# des opérations : elles ne se pointent pas et ne comptent pas deux fois.

def _vue_trois(tmp_path):
    """tx1 ventilée (10-06), tx2 et tx3 ordinaires, avant et après."""
    db = _base_ventilee(tmp_path)
    db.insert_tx(_tx(id="tx2", date="2026-06-05", date_valeur="2026-06-05",
                     libelle="CINEMA", categorie="Loisirs", montant=-20.0))
    db.insert_tx(_tx(id="tx3", date="2026-06-20", date_valeur="2026-06-20",
                     libelle="BOULANGERIE", categorie="Alimentation",
                     montant=-5.0))
    return db, _vue_operations(db)


def _cliquer_categorie(v, tx_id):
    v.handle_click(v.model.index(_ligne_de(v, tx_id), 4))


def _est_part(v, ligne):
    from comptesbudget.ui.models import PART_ROLE
    return bool(v.model.item(ligne, 0).data(PART_ROLE))


def test_clic_deplie_puis_replie(qapp, tmp_path):
    _db, v = _vue_trois(tmp_path)
    assert v.model.rowCount() == 3
    _cliquer_categorie(v, "tx1")
    assert v.model.rowCount() == 5
    i = _ligne_de(v, "tx1")
    assert v.model.item(i, 4).text() == "▾ ✂ 2 catégories"
    assert _est_part(v, i + 1) and _est_part(v, i + 2)
    assert v.model.item(i + 1, 4).text() == "Alimentation"
    assert "70,00" in v.model.item(i + 1, 7).text()
    assert v.model.item(i + 2, 4).text() == "Maison"
    assert v.model.item(i + 2, 5).text() == "Entretien"
    assert "30,00" in v.model.item(i + 2, 7).text()
    # Second clic : replié.
    _cliquer_categorie(v, "tx1")
    assert v.model.rowCount() == 3
    assert v.model.item(_ligne_de(v, "tx1"), 4).text() == "▸ ✂ 2 catégories"


def test_clic_sur_une_operation_ordinaire_ne_deplie_rien(qapp, tmp_path):
    _db, v = _vue_trois(tmp_path)
    _cliquer_categorie(v, "tx2")
    assert v.model.rowCount() == 3


def test_les_parts_restent_sous_l_operation_quel_que_soit_le_tri(qapp, tmp_path):
    _db, v = _vue_trois(tmp_path)
    _cliquer_categorie(v, "tx1")
    for col in range(v.model.columnCount()):
        for ordre in (Qt.AscendingOrder, Qt.DescendingOrder):
            v.table.sortByColumn(col, ordre)
            i = _ligne_de(v, "tx1")
            assert _est_part(v, i + 1) and _est_part(v, i + 2), (col, ordre)
            assert [v.model.item(i + k, 4).text() for k in (1, 2)] == \
                ["Alimentation", "Maison"], (col, ordre)


def test_clic_sur_le_pointage_d_une_part_ne_pointe_rien(qapp, tmp_path):
    db, v = _vue_trois(tmp_path)
    _cliquer_categorie(v, "tx1")
    v.handle_click(v.model.index(_ligne_de(v, "tx1") + 1, 0))
    assert not next(t for t in db.list_tx() if t["id"] == "tx1")["pointee"]


def test_selection_avec_les_parts_donne_l_operation_une_fois(qapp, tmp_path):
    from comptesbudget.ui.impression import lignes_affichees
    _db, v = _vue_trois(tmp_path)
    _cliquer_categorie(v, "tx1")
    v.table.selectAll()
    assert sorted(v.selected_tx_ids()) == ["tx1", "tx2", "tx3"]
    # Export CSV et impression : chaque opération une seule fois.
    assert sorted(t["id"] for t in v.operations_affichees()) == ["tx1", "tx2", "tx3"]
    assert sorted(t["id"] for t in lignes_affichees(v)) == ["tx1", "tx2", "tx3"]


def test_reste_deplie_apres_un_rechargement(qapp, tmp_path):
    _db, v = _vue_trois(tmp_path)
    _cliquer_categorie(v, "tx1")
    v.reload_from_db()
    assert v.model.rowCount() == 5


# ── Le même dépliage dans la Recherche globale ──────────────────────

def _recherche_trois(tmp_path):
    from comptesbudget.ui.search import GlobalSearchDialog
    db, _v = _vue_trois(tmp_path)
    return GlobalSearchDialog(None, db)


def test_recherche_clic_deplie_puis_replie(qapp, tmp_path):
    dlg = _recherche_trois(tmp_path)
    assert dlg.model.rowCount() == 3
    i = _ligne_de(dlg, "tx1")
    dlg._clic(dlg.model.index(i, 4))
    assert dlg.model.rowCount() == 5
    i = _ligne_de(dlg, "tx1")
    assert dlg.model.item(i, 4).text() == "▾ ✂ 2 catégories"
    assert _est_part(dlg, i + 1) and _est_part(dlg, i + 2)
    dlg._clic(dlg.model.index(i, 4))
    assert dlg.model.rowCount() == 3


def test_recherche_reste_depliee_quand_on_tape(qapp, tmp_path):
    dlg = _recherche_trois(tmp_path)
    dlg._clic(dlg.model.index(_ligne_de(dlg, "tx1"), 4))
    dlg.edit.setText("100,00")                # le montant du ticket seul
    assert dlg.model.rowCount() == 3          # l'opération et ses deux parts


def test_recherche_imprime_chaque_operation_une_fois(qapp, tmp_path):
    from comptesbudget.ui.search import ApercuRecherche
    dlg = _recherche_trois(tmp_path)
    dlg._clic(dlg.model.index(_ligne_de(dlg, "tx1"), 4))
    apercu = ApercuRecherche(None, dlg.db, dlg)
    assert apercu.browser.toPlainText().count("SUPERMARCHE") == 1


def test_les_parts_s_ecrivent_en_bleu_nuit(qapp, tmp_path):
    """Couleur de police propre aux parts (demande du 21-11-2026) : on les
    distingue des opérations, grises une fois pointées."""
    from comptesbudget.theme import T
    _db, v = _vue_trois(tmp_path)
    _cliquer_categorie(v, "tx1")
    i = _ligne_de(v, "tx1")
    for col in (3, 4, 5, 7):
        couleur = v.model.item(i + 1, col).foreground().color().name()
        assert couleur.lower() == T["bleu_nuit"].lower(), col


# ── Montant modifié d'une opération ventilée ────────────────────────
# Les parts suivent toujours le montant (somme juste au centime), quel que
# soit le chemin : fenêtre de modification, virement lié, import.

def _montants(db, tx_id="tx1"):
    return [round(p["montant"], 2) for p in db.parts_de(tx_id)]


def test_montant_augmente_la_premiere_part_prend_la_difference(tmp_path):
    db = _base_ventilee(tmp_path)
    db.update_tx("tx1", {"montant": -110.0})
    assert _montants(db) == [-80.0, -30.0]
    assert [p["categorie"] for p in db.parts_de("tx1")] == ["Alimentation", "Maison"]


def test_montant_diminue_la_premiere_part_rend_la_difference(tmp_path):
    db = _base_ventilee(tmp_path)
    db.update_tx("tx1", {"montant": -50.0})
    assert _montants(db) == [-20.0, -30.0]


def test_montant_trop_petit_les_parts_baissent_en_proportion(tmp_path):
    db = _base_ventilee(tmp_path)
    db.update_tx("tx1", {"montant": -25.0})       # 70 → +5 : impossible
    assert _montants(db) == [-17.5, -7.5]


def test_proportion_juste_au_centime(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.enregistrer_parts("tx1", [
        {"categorie": "A", "montant": -33.34}, {"categorie": "B", "montant": -33.33},
        {"categorie": "C", "montant": -33.33}])
    db.update_tx("tx1", {"montant": -10.0})
    m = _montants(db)
    assert round(sum(m) * 100) == -1000
    assert all(x < 0 for x in m)


def test_montant_change_de_signe_la_ventilation_est_retiree(tmp_path):
    db = _base_ventilee(tmp_path)
    db.update_tx("tx1", {"montant": 100.0})
    assert db.parts_de("tx1") == []


def test_montant_a_zero_la_ventilation_est_retiree(tmp_path):
    db = _base_ventilee(tmp_path)
    db.update_tx("tx1", {"montant": 0.0})
    assert db.parts_de("tx1") == []


def test_autre_champ_ou_meme_montant_ne_touche_pas_les_parts(tmp_path):
    db = _base_ventilee(tmp_path)
    db.update_tx("tx1", {"libelle": "AUTRE", "montant": -100.0})
    assert _montants(db) == [-70.0, -30.0]


def test_ajuster_rend_ce_qui_s_est_passe(tmp_path):
    db = _base_ventilee(tmp_path)
    avant = db.parts_de("tx1")
    db.update_tx("tx1", {"montant": -110.0})
    from comptesbudget.ui.dialogs import message_parts_ajustees
    texte = message_parts_ajustees(avant, db.parts_de("tx1"))
    assert "Alimentation" in texte and "70,00" in texte and "80,00" in texte
    assert "Maison" not in texte                 # inchangée : pas citée
    assert message_parts_ajustees(avant, avant) == ""
    assert "retirée" in message_parts_ajustees(avant, [])


def test_modifier_le_montant_depuis_operations_previent(qapp, tmp_path, monkeypatch):
    """Parcours complet : fenêtre de modification de l'onglet Opérations,
    montant corrigé, message « Ventilation ajustée »."""
    from PySide6.QtWidgets import QDialog
    from comptesbudget.ui import dialogs
    from comptesbudget.ui.views import operations
    db = _base_ventilee(tmp_path)
    v = _vue_operations(db)

    class FausseFenetre:
        def __init__(self, parent, tx, *a, **k):
            self.tx = tx
        def exec(self):
            vals = {k: self.tx[k] for k in ("libelle", "categorie", "sous_cat",
                                            "date", "date_valeur", "type", "info")}
            vals["montant"] = -110.0
            self.enregistreur(vals)
            return QDialog.Accepted

    messages = []
    monkeypatch.setattr(operations, "TxDialog", FausseFenetre)
    monkeypatch.setattr(dialogs.QMessageBox, "information",
                        staticmethod(lambda _p, titre, texte: messages.append(titre)))
    v.table.selectRow(_ligne_de(v, "tx1"))
    v.edit_selected()
    assert _montants(db) == [-80.0, -30.0]
    assert messages == ["Ventilation ajustée"]


def test_operation_ventilee_porte_une_etiquette_visible(qapp, tmp_path):
    """Demande du 21-11-2026 : repérer d'un coup d'œil les lignes ventilées,
    même pointées (grises). La case Catégorie devient une étiquette : fond
    bleuté, texte bleu nuit en gras."""
    from comptesbudget.theme import T
    db = _base_ventilee(tmp_path)
    db.update_tx("tx1", {"pointee": 1})
    db.insert_tx(_tx(id="tx2", libelle="CINEMA", categorie="Loisirs",
                     montant=-20.0))
    v = _vue_operations(db)
    c = v.model.item(_ligne_de(v, "tx1"), 4)
    assert c.background().color().name().lower() == T["entete_bas"].lower()
    assert c.foreground().color().name().lower() == T["bleu_nuit"].lower()
    assert c.font().bold()
    # Une opération ordinaire garde son allure.
    o = v.model.item(_ligne_de(v, "tx2"), 4)
    assert not o.font().bold()


# ── « Annuler » une suppression remet aussi les parts ───────────────

def test_annuler_la_suppression_remet_les_parts(qapp, tmp_path, monkeypatch):
    from comptesbudget.ui.views import operations
    db, v = _vue_trois(tmp_path)
    avant = db.parts_de("tx1")
    monkeypatch.setattr(operations, "confirmer", lambda *a, **k: True)
    v.table.selectRow(_ligne_de(v, "tx1"))
    v.delete_selected()
    assert db.parts_de("tx1") == []
    v.annuler_suppression()
    apres = db.parts_de("tx1")
    cle = lambda p: (p["id"], p["rang"], p["categorie"], p["sous_cat"],
                     round(p["montant"], 2), p["note"])
    assert [cle(p) for p in apres] == [cle(p) for p in avant]
    # Et la liste le montre de nouveau comme ventilée.
    assert "2 catégories" in v.model.item(_ligne_de(v, "tx1"), 4).text()


def test_restaurer_une_operation_avec_ses_parts(tmp_path):
    db = _base_ventilee(tmp_path)
    ligne = next(dict(t) for t in db.list_tx() if t["id"] == "tx1")
    ligne["_parts"] = db.parts_de("tx1")
    db.delete_tx("tx1")
    db.restaurer_tx([ligne])
    assert _montants(db) == [-70.0, -30.0]


# ── Export et fusion JSON : les parts voyagent avec leur opération ──
# Nouvelle partie « parts_operation » ({id d'opération: [parts]}), absente
# des anciens fichiers. Une opération et ses parts forment un tout : la
# version la plus récente de l'opération apporte ses parts.

def _export(db):
    import json
    from comptesbudget.sync import db_snapshot
    # Aller-retour par le texte JSON, comme un vrai fichier.
    return json.loads(json.dumps(db_snapshot(db), default=str))


def test_l_export_contient_les_parts(tmp_path):
    db = _base_ventilee(tmp_path)
    snap = _export(db)
    parts = snap["parts_operation"]["tx1"]
    assert [(p["categorie"], p["sous_cat"], p["montant"]) for p in parts] == \
        [("Alimentation", "", -70.0), ("Maison", "Entretien", -30.0)]


def test_fusion_dans_une_base_neuve_remet_les_parts(tmp_path):
    from comptesbudget.sync import merge_remote_into_db
    snap = _export(_base_ventilee(tmp_path))
    neuve = Database(str(tmp_path / "neuve.db"))
    merge_remote_into_db(neuve, snap)
    assert _montants(neuve) == [-70.0, -30.0]
    assert "tx1" in neuve.ids_ventilees()


def test_ventiler_rend_l_operation_plus_recente(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx(updated_at="2026-01-01T00:00:00Z"))
    db.enregistrer_parts("tx1", _parts_70_30())
    maj = next(t for t in db.list_tx() if t["id"] == "tx1")["updated_at"]
    assert maj > "2026-01-01T00:00:00Z"


def test_renommer_une_part_rend_l_operation_plus_recente(tmp_path):
    db = _base_ventilee(tmp_path)
    db.update_tx("tx1", {"updated_at": "2026-01-01T00:00:00Z"})
    ligne = next(l for l in db.list_tx_deplie() if l.get("part_de"))
    db.changer_classement(ligne, {"categorie": "Courses"})
    maj = next(t for t in db.list_tx() if t["id"] == "tx1")["updated_at"]
    assert maj > "2026-01-01T00:00:00Z"


def test_fusion_ventilation_faite_ailleurs_apres_coup(tmp_path):
    """Même opération des deux côtés ; ventilée ensuite sur l'autre poste :
    la fusion apporte les parts."""
    from comptesbudget.sync import merge_remote_into_db
    ici = Database(str(tmp_path / "ici.db"))
    ici.insert_tx(_tx(updated_at="2026-01-01T00:00:00Z"))
    ailleurs = Database(str(tmp_path / "ailleurs.db"))
    ailleurs.insert_tx(_tx(updated_at="2026-01-01T00:00:00Z"))
    ailleurs.enregistrer_parts("tx1", _parts_70_30())
    merge_remote_into_db(ici, _export(ailleurs))
    assert _montants(ici) == [-70.0, -30.0]


def test_fusion_ne_plus_ventiler_fait_ailleurs(tmp_path):
    from comptesbudget.sync import merge_remote_into_db
    ici = _base_ventilee(tmp_path)
    ici.update_tx("tx1", {"updated_at": "2026-01-01T00:00:00Z"})
    ailleurs = Database(str(tmp_path / "ailleurs.db"))
    ailleurs.insert_tx(_tx(updated_at="2026-01-01T00:00:00Z"))
    ailleurs.enregistrer_parts("tx1", _parts_70_30())
    ailleurs.enregistrer_parts("tx1", [])          # « Ne plus ventiler »
    merge_remote_into_db(ici, _export(ailleurs))
    assert ici.parts_de("tx1") == []


def test_fusion_garde_les_parts_d_ici_si_elles_sont_plus_recentes(tmp_path):
    from comptesbudget.sync import merge_remote_into_db
    ailleurs = Database(str(tmp_path / "ailleurs.db"))
    ailleurs.insert_tx(_tx(updated_at="2026-01-01T00:00:00Z"))
    snap = _export(ailleurs)                       # opération non ventilée
    ici = Database(str(tmp_path / "ici.db"))
    ici.insert_tx(_tx(updated_at="2026-01-01T00:00:00Z"))
    ici.enregistrer_parts("tx1", _parts_70_30())   # plus récent
    merge_remote_into_db(ici, snap)
    assert _montants(ici) == [-70.0, -30.0]


def test_ancien_export_sans_parts_ne_touche_pas_aux_parts(tmp_path):
    from comptesbudget.sync import merge_remote_into_db
    db = _base_ventilee(tmp_path)
    snap = _export(db)
    del snap["parts_operation"]                    # fichier d'avant
    for t in snap["transactions"]:
        t["updated_at"] = "2099-01-01T00:00:00Z"   # l'opération gagne
        t["libelle"] = "AUTRE"
    merge_remote_into_db(db, snap)
    assert _montants(db) == [-70.0, -30.0]


def test_fichier_aux_parts_fausses_refuse(tmp_path):
    import copy
    from comptesbudget.sync import verifier_export
    bon = _export(_base_ventilee(tmp_path))
    assert verifier_export(bon) is None
    snap = copy.deepcopy(bon)
    snap["parts_operation"]["tx1"][0]["montant"] = -60.0   # somme 90 ≠ 100
    assert "abîmé" in verifier_export(snap)
    snap = copy.deepcopy(bon)
    snap["parts_operation"]["tx1"][0]["montant"] = "beaucoup"
    assert "abîmé" in verifier_export(snap)
    snap = copy.deepcopy(bon)
    snap["parts_operation"] = ["pas", "un", "objet"]
    assert "abîmé" in verifier_export(snap)


def test_suppression_venue_du_fichier_retire_les_parts(tmp_path):
    from comptesbudget.sync import merge_remote_into_db
    ici = _base_ventilee(tmp_path)
    ici.update_tx("tx1", {"updated_at": "2026-01-01T00:00:00Z"})
    snap = _export(ici)
    snap["transactions"] = []
    snap["parts_operation"] = {}
    snap["deletions"] = [{"entity": "transactions", "id": "tx1",
                          "deleted_at": "2099-01-01T00:00:00Z"}]
    merge_remote_into_db(ici, snap)
    assert ici.parts_de("tx1") == []


# ── Archivage : les parts suivent leur opération ────────────────────
# Tests de garde : archiver ne touche qu'à l'opération, ses parts restent
# rattachées et reviennent avec elle.

def test_archiver_sort_les_parts_des_calculs_et_desarchiver_les_rend(tmp_path):
    db = _base_ventilee(tmp_path)
    assert db.archiver("2026-12-31") == 1
    assert [l for l in db.list_tx_deplie() if l.get("part_de")] == []
    db.voir_archives = True
    assert len([l for l in db.list_tx_deplie() if l.get("part_de")]) == 2
    db.voir_archives = False
    db.desarchiver()
    assert _montants(db) == [-70.0, -30.0]
    assert len([l for l in db.list_tx_deplie() if l.get("part_de")]) == 2


def test_archive_ventilee_visible_avec_voir_les_archives(qapp, tmp_path):
    db = _base_ventilee(tmp_path)
    db.archiver("2026-12-31")
    db.voir_archives = True
    v = _vue_operations(db)
    assert "2 catégories" in v.model.item(_ligne_de(v, "tx1"), 4).text()


# ── Export CSV : l'opération ventilée et le détail de ses parts ─────

def _lire_csv(chemin):
    import csv
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f, delimiter=";"))


def test_export_csv_detaille_la_ventilation(tmp_path):
    from comptesbudget.export_csv import ecrire_csv_operations
    db = _base_ventilee(tmp_path)
    db.insert_tx(_tx(id="tx2", libelle="CINEMA", categorie="Loisirs",
                     montant=-20.0))
    ops = [dict(t) for t in db.list_tx()]
    parts = db.parts_par_operation()
    for t in ops:
        if t["id"] in parts:
            t["_parts"] = parts[t["id"]]
    chemin = str(tmp_path / "export.csv")
    assert ecrire_csv_operations(chemin, ops) == 2    # une ligne par opération
    lignes = _lire_csv(chemin)
    entetes = lignes[0]
    assert entetes[-1] == "Ventilation"
    par_libelle = {l[2]: dict(zip(entetes, l)) for l in lignes[1:]}
    sm = par_libelle["SUPERMARCHE"]
    assert sm["Catégorie"] == "Ventilée (2 catégories)"
    assert sm["Sous-catégorie"] == ""
    assert sm["Débit"] == "-100,00"                    # le total, inchangé
    assert sm["Ventilation"] == \
        "Alimentation : -70,00 ; Maison — Entretien : -30,00"
    assert par_libelle["CINEMA"]["Ventilation"] == ""
    assert par_libelle["CINEMA"]["Catégorie"] == "Loisirs"


def test_export_csv_sans_ventilation_garde_son_format(tmp_path):
    from comptesbudget.export_csv import ENTETES, ecrire_csv_operations
    chemin = str(tmp_path / "export.csv")
    ecrire_csv_operations(chemin, [_tx()])
    assert _lire_csv(chemin)[0] == ENTETES


def test_export_depuis_l_onglet_operations_porte_les_parts(qapp, tmp_path):
    _db, v = _vue_trois(tmp_path)
    ops = v.operations_affichees()
    t = next(o for o in ops if o["id"] == "tx1")
    assert len(t["_parts"]) == 2


def test_fenetre_ventiler_sans_couleur_ecrite_en_dur():
    """Mode sombre (vérifié en image le 21-11-2026) : la fenêtre « Ventiler »
    prend toutes ses couleurs dans la palette du thème (T[...]). Une couleur
    écrite en dur resterait claire en sombre, ou l'inverse."""
    import inspect
    import re
    from comptesbudget.ui import dialogs
    source = (inspect.getsource(dialogs._LignePart)
              + inspect.getsource(dialogs.VentilationDialog))
    assert not re.findall(r"#[0-9A-Fa-f]{3,8}\b|\brgb\(|Qt\.(white|black|red|gray)",
                          source)


# ── La Notice explique la ventilation ───────────────────────────────

def test_la_notice_explique_la_ventilation(qapp, tmp_path):
    """Les libellés cités par la Notice sont ceux que l'appli affiche : un
    renommage dans le code doit faire échouer ce test, pas laisser une
    notice fausse."""
    import inspect
    from comptesbudget.ui import dialogs
    from comptesbudget.ui.views.notice import NOTICE_HTML
    assert "<h3>✂ Ventiler une opération entre plusieurs catégories</h3>" in NOTICE_HTML
    # Libellés de l'appli, tels que la Notice les cite.
    assert "Ventiler entre plusieurs catégories…" in NOTICE_HTML
    # Le menu du clic droit, tel qu'il s'affiche.
    _db, v = _vue_trois(tmp_path)
    v.table.selectRow(_ligne_de(v, "tx1"))
    textes = [act.text() for act in v._construire_menu().actions()]
    assert "\u2702 Ventiler entre plusieurs cat\u00e9gories\u2026" in textes
    for libelle in ("Ne plus ventiler", "Ventilation ajustée"):
        assert libelle in NOTICE_HTML
        assert libelle in inspect.getsource(dialogs)
    for idee in ("▸ ✂ 2 catégories", "le reste du montant", "Solde",
                 "Budget", "↩ Annuler", "Ventilée (2 catégories)",
                 "Exporter vers une autre installation",
                 "Générer les échéances du mois"):
        assert idee in NOTICE_HTML, idee


# ── Double-clic sur une ligne de part (demande de l'auteur, 04-12-2026) ──────
# Il voulait compléter la sous-catégorie d'une part : le double-clic ouvrait
# la fiche de l'opération entière, qui n'a qu'une sous-catégorie. Il ouvre
# désormais la ventilation, le curseur dans la sous-catégorie de cette part.

def _fenetres_ouvertes(monkeypatch):
    """Remplace l'ouverture des deux fenêtres : on note laquelle s'ouvre (et
    ce qui a le curseur) sans rien afficher ni enregistrer."""
    from PySide6.QtWidgets import QDialog
    from comptesbudget.ui.views import operations
    ouvertes = []

    def noter(self):
        ouvertes.append((type(self).__name__, self))
        return QDialog.Rejected
    monkeypatch.setattr(operations.VentilationDialog, "exec", noter)
    monkeypatch.setattr(operations.TxDialog, "exec", noter)
    return ouvertes


def test_double_clic_sur_une_part_ouvre_la_ventilation(qapp, tmp_path, monkeypatch):
    _db, v = _vue_trois(tmp_path)
    _cliquer_categorie(v, "tx1")
    ouvertes = _fenetres_ouvertes(monkeypatch)
    # Deuxième part (Maison — Entretien), dans la colonne Sous-catégorie.
    v.table.setCurrentIndex(v.model.index(_ligne_de(v, "tx1") + 2, 5))
    v.edit_selected()
    assert [nom for nom, _d in ouvertes] == ["VentilationDialog"]
    dlg = ouvertes[0][1]
    assert dlg.focusWidget() is dlg.lignes[1].sous_cat


def test_double_clic_sur_la_premiere_part(qapp, tmp_path, monkeypatch):
    _db, v = _vue_trois(tmp_path)
    _cliquer_categorie(v, "tx1")
    ouvertes = _fenetres_ouvertes(monkeypatch)
    v.table.setCurrentIndex(v.model.index(_ligne_de(v, "tx1") + 1, 3))
    v.edit_selected()
    dlg = ouvertes[0][1]
    assert dlg.focusWidget() is dlg.lignes[0].sous_cat


def test_double_clic_sur_l_operation_ventilee_ouvre_toujours_sa_fiche(
        qapp, tmp_path, monkeypatch):
    """La ligne mère garde son comportement : la fiche (date, montant…)."""
    _db, v = _vue_trois(tmp_path)
    _cliquer_categorie(v, "tx1")
    ouvertes = _fenetres_ouvertes(monkeypatch)
    v.table.setCurrentIndex(v.model.index(_ligne_de(v, "tx1"), 3))
    v.edit_selected()
    assert [nom for nom, _d in ouvertes] == ["TxDialog"]


# ── Sous-catégorie de la ligne mère (demande de l'auteur, 04-12-2026) ────────
# La colonne Sous-catégorie d'une opération ventilée était vide. Elle montre
# celle de la PREMIÈRE part (celle qui prend le reste du montant), toujours
# à jour avec les parts, et non la sous-catégorie d'avant la ventilation.

def _vue_mere(tmp_path, parts):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx(sous_cat="Ancienne sous-catégorie"))
    db.enregistrer_parts("tx1", parts)
    v = _vue_operations(db)
    return v, v.model.item(_ligne_de(v, "tx1"), 5)


def test_ligne_mere_montre_la_sous_categorie_de_la_premiere_part(qapp, tmp_path):
    _v, cellule = _vue_mere(tmp_path, [
        {"categorie": "Alimentation", "sous_cat": "Hyper", "montant": -70.0},
        {"categorie": "Maison", "sous_cat": "Entretien", "montant": -30.0}])
    assert cellule.text() == "Hyper"
    assert "première part" in cellule.toolTip()


def test_premiere_part_sans_sous_categorie_reprend_celle_de_l_operation(
        qapp, tmp_path):
    """Première part sans sous-catégorie : celle de l'opération elle-même
    (un ticket de supermarché reste « Hyper/supermarche »), bulle qui le dit
    (demande de l'auteur, 04-12-2026)."""
    _v, cellule = _vue_mere(tmp_path, _parts_70_30())
    assert cellule.text() == "Ancienne sous-catégorie"
    assert "de l'opération" in cellule.toolTip()


def test_ni_part_ni_operation_cellule_vide(qapp, tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())                      # opération sans sous-catégorie
    db.enregistrer_parts("tx1", _parts_70_30())
    v = _vue_operations(db)
    assert v.model.item(_ligne_de(v, "tx1"), 5).text() == ""
