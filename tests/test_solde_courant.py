"""Colonne « Solde » et récapitulatif de l'onglet Opérations."""
from comptesbudget.soldes_courants import calculer_soldes_courants, solde_final


def _op(id, jour, montant, **plus):
    return {"id": id, "date": jour, "date_valeur": jour, "montant": montant,
            "categorie": "Divers", **plus}


def test_solde_apres_chaque_operation():
    ops = [_op("c", "2026-03-03", 50.0), _op("a", "2026-03-01", -10.0),
           _op("b", "2026-03-02", -20.0)]
    s = calculer_soldes_courants(ops, 1000.0, "2026-01-01")
    assert s == {"a": 990.0, "b": 970.0, "c": 1020.0}


def test_exclue_et_avant_le_depart_ne_comptent_pas():
    ops = [_op("x", "2026-03-01", -500.0, categorie="Transaction exclue"),
           _op("vieux", "2025-12-31", -7.0),
           _op("a", "2026-03-02", -10.0)]
    s = calculer_soldes_courants(ops, 100.0, "2026-01-01")
    assert s == {"a": 90.0}
    assert solde_final(ops, 100.0, "2026-01-01") == 90.0


def test_le_solde_final_est_le_meme_dans_les_deux_modes():
    ops = [_op("a", "2026-03-01", -10.0, date_valeur="2026-04-04"),
           _op("b", "2026-03-02", -20.0)]
    v = calculer_soldes_courants(ops, 100.0, "2026-01-01", "valeur")
    o = calculer_soldes_courants(ops, 100.0, "2026-01-01", "operation")
    assert v["a"] == 70.0 and o["a"] == 90.0     # l'ordre diffère
    assert v["a"] == o["b"] == solde_final(ops, 100.0, "2026-01-01")


import pytest


@pytest.fixture
def db(tmp_path):
    from comptesbudget.database import Database
    return Database(str(tmp_path / "solde.db"))


def test_vue_operations_colonne_et_recapitulatif(qapp, db):
    """Dans la vraie fenêtre : la colonne existe, un filtre ne fausse pas les
    soldes, et « Solde en banque » est celui du Bilan."""
    from datetime import date
    from comptesbudget.ui.views.operations import OperationsView
    from comptesbudget.ui.models import TxTableModel
    for t in list(db.list_tx()):
        db.delete_tx(t["id"])
    db.set_solde_initial(1000.0, "2026-01-01")
    base = {"compte_id": db.compte_id, "categorie": "Divers", "sous_cat": "",
            "libelle": "", "libelle_op": "", "reference": "", "info": "",
            "type": "", "pointee": 0}
    for id_, jour, m, p in (("a", "2026-03-01", -10.0, 1),
                            ("b", "2026-03-02", -20.0, 0),
                            ("c", "2026-03-03", 5.0, 1)):
        db.insert_tx({**base, "id": id_, "date": jour, "date_valeur": jour,
                      "montant": m, "pointee": p, "libelle": f"Op {id_}"})
    vue = OperationsView(db)
    vue.reload_from_db()
    assert vue.model.columnCount() == 10
    col = TxTableModel.HEADERS_SOLDE.index("Solde")
    texte = {vue.model.item(r, 0).data(0x100): vue.model.item(r, col).text()
             for r in range(vue.model.rowCount())}
    assert "990,00" in texte["a"] and "975,00" in texte["c"]
    # Un filtre ne change pas les soldes affichés
    vue.pt_filter.setCurrentText("Non pointées")
    assert len(vue.filtered) == 1
    assert "970,00" in vue.model.item(0, col).text()
    # Récapitulatif : en banque = pointées seulement ; final = tout
    vue.pt_filter.setCurrentText("Toutes")
    assert "975,00" in vue.lbl_final.text()
    attendu = db.soldes_compte(db.compte_id, date.today().isoformat())["banque"]
    assert attendu == 995.0 and "995,00" in vue.lbl_banque.text()
    # Les écrans Recherche et Catégories gardent leurs 9 colonnes
    assert TxTableModel().columnCount() == 9


def test_export_csv_ajoute_la_colonne_solde_seulement_si_elle_existe(tmp_path):
    """L'export des Opérations porte le solde en dernière colonne ; sans
    solde (autre écran), le format d'avant ne change pas."""
    import csv
    from comptesbudget.export_csv import ecrire_csv_operations
    base = {"id": "x", "date": "2026-03-01", "date_valeur": "2026-03-01",
            "libelle": "A", "categorie": "Divers", "montant": -10.0}

    def lire(chemin):
        with open(chemin, encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f, delimiter=";"))
    avec = tmp_path / "avec.csv"
    ecrire_csv_operations(str(avec), [{**base, "solde_courant": 990.0},
                                      {**base, "id": "y", "solde_courant": None}])
    l = lire(avec)
    assert l[0][-1] == "Solde" and l[1][-1] == "990,00" and l[2][-1] == ""
    sans = tmp_path / "sans.csv"
    ecrire_csv_operations(str(sans), [base])
    assert lire(sans)[0][-1] == "Pointée"


def test_impression_ajoute_la_colonne_solde_seulement_si_elle_existe():
    from comptesbudget.ui.impression import html_operations
    base = {"id": "x", "date": "2026-03-01", "date_valeur": "2026-03-01",
            "libelle": "A", "categorie": "Divers", "montant": -10.0}
    avec = html_operations([{**base, "solde_courant": 1234.5}], [], "valeur")
    assert "Solde" in avec and "1" in avec and "234,50" in avec
    sans = html_operations([base], [], "valeur")
    assert "Solde" not in sans


def test_compteur_du_haut_et_bulle_du_total(qapp, db):
    """Le compteur ne dit plus que le nombre de lignes ; le total des lignes
    pointées est dans la bulle d'aide du « Total » du bas."""
    from comptesbudget.ui.views.operations import OperationsView
    db.set_solde_initial(0.0, "2026-01-01")
    base = {"compte_id": db.compte_id, "categorie": "Divers", "sous_cat": "",
            "libelle": "x", "libelle_op": "", "reference": "", "info": "",
            "type": ""}
    for id_, m, p in (("a", -10.0, 1), ("b", -20.0, 0)):
        db.insert_tx({**base, "id": id_, "date": "2026-03-01",
                      "date_valeur": "2026-03-01", "montant": m, "pointee": p})
    vue = OperationsView(db)
    vue.reload_from_db()
    assert vue.lbl_count.text() == "2 opérations"
    aide = vue.lbl_total.toolTip()
    assert "date de valeur" in aide and "✔ pointées" in aide and "10,00" in aide


# 19-11-2026 (relevé sous Linux, opérations d'un même jour) : à date égale,
# le tableau gardait l'ordre de la base alors que le Solde était calculé dans
# un autre ordre (date, autre date, identifiant). La colonne Solde ne se
# lisait plus de ligne en ligne.
def _soldes_lus_dans_l_ordre(qapp, mode):
    from PySide6.QtCore import Qt
    from comptesbudget.ui.models import TxTableModel

    ops = [_op("m", "2026-11-10", -21.70, date="2026-11-08"),
           _op("b", "2026-11-10", -826.96),
           _op("z", "2026-11-10", -69.98, date="2026-11-09"),
           _op("d", "2026-11-10", 1192.55),
           _op("a", "2026-11-10", -831.01),
           _op("x", "2026-11-09", -15.87)]
    soldes = calculer_soldes_courants(ops, 1000.0, "2026-01-01", mode)
    for t in ops:
        t["solde_courant"] = soldes[t["id"]]
    modele = TxTableModel(avec_solde=True)
    modele.load(ops)
    col = (TxTableModel.COL_DATE_VALEUR if mode == "valeur"
           else TxTableModel.COL_DATE_OP)
    modele.sort(col, Qt.DescendingOrder)
    par_id = {t["id"]: t for t in ops}
    return [par_id[modele.item(r, 0).data(Qt.UserRole)]
            for r in range(modele.rowCount())]


def test_a_date_egale_le_solde_se_lit_de_ligne_en_ligne(qapp):
    for mode in ("valeur", "operation"):
        lignes = _soldes_lus_dans_l_ordre(qapp, mode)
        for haut, bas in zip(lignes, lignes[1:]):
            assert round(haut["solde_courant"] - haut["montant"], 2) ==                 bas["solde_courant"], (mode, haut["id"], bas["id"])
