"""Analyse critique du 25-11-2026 : deux défauts d'import qui faussaient les
comptes sans un mot.

1. QIF : la dernière opération d'un fichier qui ne se termine pas par « ^ »
   (la marque de fin d'opération) était perdue.
2. CSV et QIF : un montant écrit avec un seul séparateur suivi de trois
   chiffres (« 1,250 ») est lu comme des milliers (1 250 €). La règle reste
   (« 1.250 » veut souvent dire 1 250 €), mais l'import le signale.

Valeurs inventées et rondes.
"""
from comptesbudget.csv_import import import_csv_text
from comptesbudget.database import Database
from comptesbudget.qif_import import import_qif_text, lire_qif


# ── 1. QIF sans « ^ » final ───────────────────────────────────────────────

def test_qif_derniere_operation_sans_marque_de_fin_gardee():
    operations, _, illisibles = lire_qif(
        "!Type:Bank\nD01/07/2026\nT-10,00\nPMAGASIN A\n^\n"
        "D02/07/2026\nT-20,00\nPMAGASIN B\n")
    assert [op.libelle for op in operations] == ["MAGASIN A", "MAGASIN B"]
    assert illisibles == 0


def test_qif_une_seule_operation_sans_marque_de_fin():
    operations, _, _ = lire_qif("!Type:Bank\nD01/07/2026\nT-10,00\nPMAGASIN A")
    assert len(operations) == 1
    assert operations[0].montant == -10.0


def test_qif_sans_marque_de_fin_importee_en_base(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    res = import_qif_text(
        "!Type:Bank\nD01/07/2026\nT-10,00\nPMAGASIN A\n^\n"
        "D02/07/2026\nT-20,00\nPMAGASIN B\n", db)
    assert res.importees == 2


def test_qif_derniere_operation_illisible_sans_marque_de_fin_signalee():
    rejets = []
    operations, _, illisibles = lire_qif(
        "!Type:Bank\nD01/07/2026\nT-10,00\nPMAGASIN A\n^\n"
        "D02/07/2026\nTabc\nPMAGASIN B\n", rejets)
    assert len(operations) == 1 and illisibles == 1
    assert "MAGASIN B" in rejets[0]


def test_qif_bloc_de_compte_final_sans_marque_ne_cree_pas_d_operation():
    # Un fichier qui finit sur un bloc « !Account » non fermé n'a pas
    # d'opération à rattraper.
    operations, _, _ = lire_qif(
        "!Type:Bank\nD01/07/2026\nT-10,00\nPMAGASIN A\n^\n"
        "!Account\nNCompte joint\nTBank\n")
    assert len(operations) == 1


# ── 2. Montant à trois chiffres après le séparateur ───────────────────────

def test_lu_en_milliers_reconnait_le_cas_ambigu():
    from comptesbudget.csv_import import lu_en_milliers
    assert lu_en_milliers("1,250")
    assert lu_en_milliers("-1.250")
    assert lu_en_milliers("12,500 €")
    # Sans ambiguïté : deux séparateurs, ou pas trois chiffres derrière.
    assert not lu_en_milliers("1.250,00")
    assert not lu_en_milliers("1,250.00")
    assert not lu_en_milliers("1.250.000")
    assert not lu_en_milliers("12,50")
    assert not lu_en_milliers("1250")
    assert not lu_en_milliers("")
    assert not lu_en_milliers(None)


def test_csv_montant_lu_en_milliers_signale(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    res = import_csv_text("Date;Libelle;Montant\n"
                          "05/09/2026;LIBRAIRIE;-1,250\n"
                          "06/09/2026;BOULANGERIE;-4,50\n", db)
    assert res.importees == 2
    # La lecture ne change pas : 1 250 €.
    montants = sorted(r["montant"] for r in db.list_tx())
    assert montants == [-1250.0, -4.5]
    # Mais la ligne est signalée, telle qu'écrite dans le fichier.
    assert len(res.milliers) == 1
    assert "LIBRAIRIE" in res.milliers[0] and "-1,250" in res.milliers[0]


def test_csv_debit_credit_lu_en_milliers_signale(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    res = import_csv_text("Date;Libelle;Debit;Credit\n"
                          "05/09/2026;VIREMENT RECU;;2.000\n", db)
    assert len(res.milliers) == 1 and "VIREMENT RECU" in res.milliers[0]


def test_csv_sans_cas_ambigu_rien_signale(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    res = import_csv_text("Date;Libelle;Montant\n"
                          "05/09/2026;LIBRAIRIE;-1.250,00\n", db)
    assert res.milliers == ()


def test_qif_montant_lu_en_milliers_signale(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    res = import_qif_text(
        "!Type:Bank\nD01/07/2026\nT-1,250\nPMAGASIN A\n^\n", db)
    assert res.importees == 1
    assert len(res.milliers) == 1 and "MAGASIN A" in res.milliers[0]


def test_compte_rendu_annonce_les_montants_lus_en_milliers():
    from comptesbudget.ui.main_window import texte_milliers
    texte = texte_milliers([("releve.csv",
                             "05/09/2026 ; -1,250 ; LIBRAIRIE : lu -1 250,00 €")])
    assert "milliers" in texte and "LIBRAIRIE" in texte
    assert "Vérifiez" in texte
    assert texte_milliers([]) == ""
