"""Envois Wero : le libellé affiché ne garde que le nom du destinataire.

La banque écrit « ENVOI WERO PRENOM NOM » ; l'utilisateur renommait chaque
opération à la main pour ne garder que le nom (demande du 04-12-2026).
Désormais l'import retire « ENVOI WERO » du libellé affiché. Le libellé
d'origine de la banque reste dans libelle_op : les règles, la recherche et
la détection des doublons le lisent toujours.
Données inventées.
"""
import pytest

from comptesbudget.csv_import import import_csv_text
from comptesbudget.database import Database
from comptesbudget.labels import sans_prefixe_wero

ENTETE = ("Date de comptabilisation;Libelle simplifie;Libelle operation;"
          "Reference;Informations complementaires;Type operation;Categorie;"
          "Sous categorie;Debit;Credit;Date operation;Date de valeur;"
          "Pointage operation\n")
LIGNE_WERO = ("04/12/2026;ENVOI WERO JEAN EXEMPLE;ENVOI WERO JEAN EXEMPLE;;;"
              "Virement;;;-30,00;;04/12/2026;04/12/2026;x\n")
RELEVE = ENTETE + LIGNE_WERO


@pytest.fixture
def db(tmp_path):
    base = Database(str(tmp_path / "comptes.db"))
    base.set_setting("initial_date", "2020-01-01")
    base.set_setting("initial_balance", "100.0")
    return base


def _operations(db):
    return [dict(r) for r in db.conn.execute(
        "SELECT libelle, libelle_op, categorie, sous_cat FROM transactions")]


@pytest.mark.parametrize("brut, attendu", [
    ("ENVOI WERO JEAN EXEMPLE", "JEAN EXEMPLE"),
    ("Envoi Wero Jean Exemple", "Jean Exemple"),
    ("  ENVOI  WERO   JEAN E ", "JEAN E"),
    # Rien d'autre n'est touché.
    ("VIR WERO DE JEAN EXEMPLE", "VIR WERO DE JEAN EXEMPLE"),
    ("BOULANGERIE ENVOI WERO", "BOULANGERIE ENVOI WERO"),
    # Jamais de libellé vide.
    ("ENVOI WERO", "ENVOI WERO"),
])
def test_sans_prefixe_wero(brut, attendu):
    assert sans_prefixe_wero(brut) == attendu


def test_import_retire_envoi_wero_et_garde_l_origine(db):
    import_csv_text(RELEVE, db)
    (op,) = _operations(db)
    assert op["libelle"] == "JEAN EXEMPLE"
    assert op["libelle_op"] == "ENVOI WERO JEAN EXEMPLE"


def test_une_regle_sur_le_libelle_de_la_banque_marche_encore(db):
    db.insert_rule({"id": "r1", "pattern": "ENVOI WERO JEAN EXEMPLE",
                    "amount": None, "categorie": "Famille",
                    "sous_cat": "Virement emis", "no_overwrite": 0,
                    "created_at": "2026-12-04", "sens": "debit"})
    import_csv_text(RELEVE, db)
    (op,) = _operations(db)
    assert (op["categorie"], op["sous_cat"]) == ("Famille", "Virement emis")


def test_reimporter_le_releve_ne_cree_pas_de_doublon(db):
    import_csv_text(RELEVE, db)
    import_csv_text(RELEVE, db)
    assert len(_operations(db)) == 1
