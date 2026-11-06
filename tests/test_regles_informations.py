"""Les règles lisent aussi les « Informations complémentaires » du relevé
(demande de l'auteur, 06-11-2026).

Un organisme verse sous le MÊME libellé deux choses différentes : une rente
chaque mois et des remboursements de soins. Seule la colonne « Informations
complementaires » du relevé les distingue (« RENTE » ou « FRAIS MEDICAUX »).
Les règles ne lisaient que le libellé, le libellé d'origine et la
référence : un remboursement tombait dans la catégorie de la rente.
Données inventées.
"""
import pytest

from comptesbudget.csv_import import import_csv_text
from comptesbudget.database import Database
from comptesbudget.rules import apply_rules_to_tx, matches_rule

ENTETE = ("Date de comptabilisation;Libelle simplifie;Libelle operation;"
          "Reference;Informations complementaires;Type operation;Categorie;"
          "Sous categorie;Debit;Credit;Date operation;Date de valeur;"
          "Pointage operation\n")
RELEVE = (ENTETE
          + "04/11/2026;CAISSE EXEMPLE PRESTAT;VIR SEPA CAISSE EXEMPLE PRESTAT;"
            "REF001;CAISSE-EXEMPLE - RENTE-0001;Virement recu;;;;+800,00;"
            "04/11/2026;04/11/2026;x\n"
          + "06/11/2026;CAISSE EXEMPLE PRESTAT;VIR SEPA CAISSE EXEMPLE PRESTAT;"
            "REF002;CAISSE-EXEMPLE - FRAIS MEDICAUX-0002;Virement recu;;;;+3,00;"
            "06/11/2026;06/11/2026;x\n")


def _regle(id_, motif, sous_cat):
    return {"id": id_, "pattern": motif, "amount": None,
            "categorie": "Revenus", "sous_cat": sous_cat, "no_overwrite": 0,
            "created_at": "2026-11-06", "sens": "credit"}


RENTE = _regle("r1", "CAISSE EXEMPLE PRESTAT", "Rente")
SOINS = _regle("r2", "CAISSE-EXEMPLE - FRAIS MEDICAUX", "Remboursements soins")


def _tx(info):
    return {"libelle": "CAISSE EXEMPLE PRESTAT",
            "libelle_op": "VIR SEPA CAISSE EXEMPLE PRESTAT",
            "reference": "", "info": info, "montant": 3.0}


def test_une_regle_lit_les_informations():
    assert matches_rule(_tx("CAISSE-EXEMPLE - FRAIS MEDICAUX-0002"), SOINS)
    assert not matches_rule(_tx("CAISSE-EXEMPLE - RENTE-0001"), SOINS)


def test_la_regle_la_plus_precise_l_emporte():
    """À égalité, la règle au motif le plus long passe devant."""
    _, f = apply_rules_to_tx(_tx("CAISSE-EXEMPLE - FRAIS MEDICAUX-0002"),
                             [RENTE, SOINS])
    assert f["sous_cat"] == "Remboursements soins"
    _, f = apply_rules_to_tx(_tx("CAISSE-EXEMPLE - RENTE-0001"), [RENTE, SOINS])
    assert f["sous_cat"] == "Rente"


@pytest.fixture
def db(tmp_path):
    d = Database(str(tmp_path / "r.db"))
    d.set_setting("initial_date", "2020-01-01")
    d.insert_rule(RENTE)
    d.insert_rule(SOINS)
    return d


def test_a_l_import(db):
    import_csv_text(RELEVE, db)
    rows = db.conn.execute(
        "SELECT montant, sous_cat FROM transactions ORDER BY date").fetchall()
    assert [(r[0], r[1]) for r in rows] == [
        (800.0, "Rente"), (3.0, "Remboursements soins")]
