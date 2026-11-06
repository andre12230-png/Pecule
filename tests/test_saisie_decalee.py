"""Une saisie à la main (échéance pointée d'avance, par exemple) passée à la
banque un ou quelques jours plus tard (demande de l'auteur, 06-11-2026).

Une échéance du Prévisionnel prévue le 4 et pointée à la main le 4 ; la
banque prélève le 5. À l'import, Pécule ne rapprochait une saisie à la main
que sur la MÊME date : la ligne du relevé entrait en double. Désormais, la
ligne du relevé complète la saisie (date, référence et libellé de la
banque), à condition qu'il n'y ait aucun doute : même montant exact, quatre
jours d'écart au plus, ni l'une ni l'autre payée par carte, une seule saisie
possible et une seule ligne du relevé possible.
Données inventées.
"""
import pytest

from comptesbudget.csv_import import import_csv_text
from comptesbudget.database import Database

ENTETE = ("Date de comptabilisation;Libelle simplifie;Libelle operation;"
          "Reference;Informations complementaires;Type operation;Categorie;"
          "Sous categorie;Debit;Credit;Date operation;Date de valeur;"
          "Pointage operation\n")


def _ligne(jour, ref, montant="-50,00", type_op="Prelevement"):
    return (f"{jour:02d}/11/2026;ASSUREUR EXEMPLE;PRLV ASSUREUR EXEMPLE;{ref};;"
            f"{type_op};Banque et assurances;Autre;{montant};;"
            f"{jour:02d}/11/2026;{jour:02d}/11/2026;x\n")


def _saisie(db, jour, type_op="Prelevement", pointee=1, montant=-50.0):
    db.insert_tx({
        "id": f"saisie-{jour}-{type_op}", "date": f"2026-11-{jour:02d}",
        "date_valeur": f"2026-11-{jour:02d}", "libelle": "Assurance auto",
        "libelle_op": "Assurance auto", "reference": "", "type": type_op,
        "categorie": "Banque et assurances", "sous_cat": "Assurance Auto",
        "info": "", "montant": montant, "pointee": pointee, "prevue": 0})


@pytest.fixture
def db(tmp_path):
    d = Database(str(tmp_path / "s.db"))
    d.set_setting("initial_date", "2020-01-01")
    return d


def _ops(db):
    return [dict(r) for r in db.conn.execute(
        "SELECT * FROM transactions ORDER BY date, id")]


def test_un_jour_d_ecart_complete_la_saisie(db):
    _saisie(db, 4)
    r = import_csv_text(ENTETE + _ligne(5, "REF5"), db)
    assert r.importees == 0
    ops = _ops(db)
    assert len(ops) == 1
    o = ops[0]
    # La banque donne la date et la référence ; le libellé et la
    # catégorie choisis par l'utilisateur restent.
    assert (o["date"], o["reference"], o["libelle"], o["sous_cat"],
            o["pointee"]) == ("2026-11-05", "REF5", "Assurance auto",
                              "Assurance Auto", 1)
    assert o["libelle_op"] == "PRLV ASSUREUR EXEMPLE"


def test_reimporter_ensuite_ne_double_rien(db):
    _saisie(db, 4)
    releve = ENTETE + _ligne(5, "REF5")
    import_csv_text(releve, db)
    r = import_csv_text(releve, db)
    assert r.importees == 0
    assert len(_ops(db)) == 1


def test_saisie_non_pointee_aussi(db):
    _saisie(db, 4, pointee=0)
    import_csv_text(ENTETE + _ligne(6, "REF6"), db)
    ops = _ops(db)
    assert len(ops) == 1 and ops[0]["pointee"] == 1


def test_un_pointage_n_est_jamais_retire(db):
    """La banque ne confirme pas encore (pointage vide) : la saisie pointée
    à la main le reste."""
    _saisie(db, 4)
    ligne = _ligne(5, "REF5").replace(";x\n", ";\n")
    import_csv_text(ENTETE + ligne, db)
    assert _ops(db)[0]["pointee"] == 1


def test_cinq_jours_c_est_trop(db):
    _saisie(db, 4)
    r = import_csv_text(ENTETE + _ligne(9, "REF9"), db)
    assert r.importees == 1
    assert len(_ops(db)) == 2


def test_deux_lignes_du_releve_possibles_rien_n_est_rapproche(db):
    """Deux prélèvements du même montant à deux jours d'écart : on ne peut
    pas savoir lequel est la saisie. Mieux vaut un doublon visible qu'une
    dépense avalée."""
    _saisie(db, 4)
    r = import_csv_text(ENTETE + _ligne(5, "REF5") + _ligne(6, "REF6"), db)
    assert r.importees == 2
    assert len(_ops(db)) == 3


def test_deux_saisies_possibles_rien_n_est_rapproche(db):
    _saisie(db, 3)
    _saisie(db, 4, type_op="Virement")
    r = import_csv_text(ENTETE + _ligne(5, "REF5"), db)
    assert r.importees == 1


def test_les_achats_par_carte_ne_sont_pas_concernes(db):
    """Deux achats du même montant à quelques jours d'écart sont courants à
    la carte : jamais rapprochés ainsi."""
    _saisie(db, 4, type_op="Carte bancaire")
    r = import_csv_text(ENTETE + _ligne(5, "REF5", type_op="Carte bancaire"), db)
    assert r.importees == 1


def test_montant_different_pas_rapproche(db):
    _saisie(db, 4)
    r = import_csv_text(ENTETE + _ligne(5, "REF5", montant="-50,01"), db)
    assert r.importees == 1


def test_meme_date_inchange(db):
    """Le cas de la même date était déjà reconnu : il l'est toujours."""
    _saisie(db, 5)
    r = import_csv_text(ENTETE + _ligne(5, "REF5"), db)
    assert r.importees == 0
    assert len(_ops(db)) == 1
