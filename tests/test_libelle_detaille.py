"""Relevés à deux colonnes de libellé (Caisse d'Épargne et autres BPCE).

Le relevé CSV donne un « Libelle simplifie » (« FRAIS BANCAIRES ») et un
« Libelle operation » détaillé (« COM CB INT LIBRAIRIE EXEMPLE »). Pécule ne
gardait que le premier : le détail était perdu, et une règle ou une recherche
sur ses mots ne trouvait rien (constaté le 05-11-2026).

Désormais le libellé simplifié reste le libellé affiché, et le détail est
rangé dans « libellé d'origine » (libelle_op), que lisent les règles et la
recherche. Sans créer de doublon à la réimportation.
Données inventées.
"""
import pytest

from comptesbudget.csv_import import import_csv_text
from comptesbudget.database import Database

ENTETE = ("Date de comptabilisation;Libelle simplifie;Libelle operation;"
          "Reference;Informations complementaires;Type operation;Categorie;"
          "Sous categorie;Debit;Credit;Date operation;Date de valeur;"
          "Pointage operation\n")
LIGNE_FRAIS = ("06/10/2026;FRAIS BANCAIRES;COM CB INT LIBRAIRIE EXEMPLE;;;"
               "Frais bancaires;Banque et assurances;;-1,00;;06/10/2026;"
               "06/10/2026;x\n")
LIGNE_PAIN = ("07/10/2026;BOULANGERIE;CB BOULANGERIE DU COIN;;;"
              "Carte bancaire;Alimentation;;-5,00;;07/10/2026;07/10/2026;x\n")
RELEVE = ENTETE + LIGNE_FRAIS + LIGNE_PAIN


@pytest.fixture
def db(tmp_path):
    base = Database(str(tmp_path / "comptes.db"))
    base.set_setting("initial_date", "2020-01-01")
    base.set_setting("initial_balance", "100.0")
    return base


def _operations(db):
    return [dict(r) for r in db.conn.execute(
        "SELECT id, libelle, libelle_op, categorie, sous_cat "
        "FROM transactions ORDER BY date")]


def test_le_libelle_detaille_est_garde(db):
    import_csv_text(RELEVE, db)
    ops = _operations(db)
    assert [(o["libelle"], o["libelle_op"]) for o in ops] == [
        ("FRAIS BANCAIRES", "COM CB INT LIBRAIRIE EXEMPLE"),
        ("BOULANGERIE", "CB BOULANGERIE DU COIN"),
    ]


def test_une_regle_reconnait_le_libelle_detaille(db):
    db.insert_rule({"id": "r1", "pattern": "COM CB INT LIBRAIRIE",
                    "amount": None, "categorie": "Banque et assurances",
                    "sous_cat": "Frais bancaires", "no_overwrite": 0,
                    "created_at": "2026-11-05", "sens": "debit"})
    import_csv_text(RELEVE, db)
    frais = _operations(db)[0]
    assert (frais["categorie"], frais["sous_cat"]) == (
        "Banque et assurances", "Frais bancaires")


def test_reimporter_le_meme_releve_ne_double_rien(db):
    import_csv_text(RELEVE, db)
    resultat = import_csv_text(RELEVE, db)
    assert (resultat.importees, resultat.doublons) == (0, 2)
    assert len(_operations(db)) == 2


def test_operation_renommee_puis_releve_reimporte(db):
    """Le libellé affiché renommé, l'opération doit encore être reconnue :
    par son libellé détaillé, puisque c'est lui qui est gardé."""
    import_csv_text(RELEVE, db)
    frais = _operations(db)[0]
    db.update_tx(frais["id"], {"libelle": "Commission carte"})
    resultat = import_csv_text(RELEVE, db)
    assert (resultat.importees, resultat.doublons) == (0, 2)


def test_operation_importee_avant_la_correction(db):
    """Une opération importée par une version précédente porte le libellé
    simplifié dans libelle_op : la réimportation la reconnaît toujours, même
    renommée."""
    import_csv_text(RELEVE, db)
    for o in _operations(db):
        db.update_tx(o["id"], {"libelle_op": o["libelle"]})
    frais = _operations(db)[0]
    db.update_tx(frais["id"], {"libelle": "Commission carte"})
    resultat = import_csv_text(RELEVE, db)
    assert (resultat.importees, resultat.doublons) == (0, 2)


def test_releve_a_une_seule_colonne_de_libelle_inchange(db):
    import_csv_text("Date;Libellé;Montant\n05/01/2024;BOULANGERIE;-5,00\n", db)
    assert [(o["libelle"], o["libelle_op"]) for o in _operations(db)] == [
        ("BOULANGERIE", "BOULANGERIE")]


def test_detail_vide_ou_identique(db):
    """Sans détail, ou avec le même texte, rien ne change."""
    releve = (ENTETE
              + "06/10/2026;FRAIS BANCAIRES;;;;;;;-1,00;;;;x\n"
              + "07/10/2026;BOULANGERIE;BOULANGERIE;;;;;;-5,00;;;;x\n")
    import_csv_text(releve, db)
    assert [(o["libelle"], o["libelle_op"]) for o in _operations(db)] == [
        ("FRAIS BANCAIRES", "FRAIS BANCAIRES"),
        ("BOULANGERIE", "BOULANGERIE")]
