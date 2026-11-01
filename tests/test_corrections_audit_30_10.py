"""Corrections de l'audit du 30/10/2026 : import après une correction,
archivage des opérations non pointées, sauvegarde après une reprise, filet
des erreurs imprévues, seuil unique des budgets."""
import os
import sqlite3
import sys
from datetime import date

import pytest

from comptesbudget import app, constants, sauvegarde_externe as se, utils
from comptesbudget.csv_import import import_csv_text
from comptesbudget.database import Database

ENTETE = "Date;Libelle;Montant\n"
RELEVE = (ENTETE + "01/09/2026;BOULANGERIE;-12,00\n"
          "02/09/2026;EPICERIE;-5,00\n")


@pytest.fixture
def db(tmp_path):
    base = Database(str(tmp_path / "comptes.db"))
    base.set_solde_initial(1000, "2026-01-01")
    yield base
    base.conn.close()


# ── Import après la correction d'une opération ──────────────────────────────

@pytest.mark.parametrize("champ, valeur", [("date", "2026-09-03"),
                                           ("montant", -13.0)])
def test_operation_corrigee_ne_bloque_plus_le_releve(db, champ, valeur):
    """La date ou le montant corrigés à la main ne correspondent plus au
    relevé : l'import retombait sur le même identifiant et refusait tout le
    fichier, nouvelles opérations comprises."""
    import_csv_text(RELEVE, db)
    t = next(dict(r) for r in db.list_tx() if r["libelle"] == "BOULANGERIE")
    db.update_tx(t["id"], {champ: valeur})

    res = import_csv_text(RELEVE + "04/09/2026;NOUVELLE;-7,00\n", db)

    assert res.importees == 1
    assert res.doublons == 2
    lignes = {r["libelle"]: dict(r) for r in db.list_tx()}
    assert len(db.list_tx()) == 3
    assert "NOUVELLE" in lignes
    assert lignes["BOULANGERIE"][champ] == valeur    # la correction est gardée


def test_operation_corrigee_est_pointee_par_le_releve(db):
    """Elle reste reconnue : le relevé la confirme comme toute autre ligne."""
    releve = "Date;Libelle;Montant;Pointage operation\n"
    import_csv_text(releve + "01/09/2026;BOULANGERIE;-12,00;\n", db)
    t = dict(db.list_tx()[0])
    assert not t["pointee"]
    db.update_tx(t["id"], {"montant": -13.0})

    res = import_csv_text(releve + "01/09/2026;BOULANGERIE;-12,00;x\n", db)

    assert res.pointees == 1
    assert dict(db.list_tx()[0])["pointee"] == 1


# ── Archivage des opérations non pointées ───────────────────────────────────

def _deux_operations(db):
    import_csv_text("Date;Libelle;Montant;Pointage operation\n"
                    "10/01/2026;POINTEE;-100,00;x\n"
                    "11/01/2026;EN ATTENTE;-40,00;\n"
                    "12/01/2026;SORTIE DU CALCUL;-9,00;\n", db)
    t = next(dict(r) for r in db.list_tx()
             if r["libelle"] == "SORTIE DU CALCUL")
    db.update_tx(t["id"], {"categorie": "Transaction exclue"})


def test_non_pointees_comptees_avant_archivage(db):
    _deux_operations(db)
    assert db.non_pointees_a_archiver("2026-06-30") == (1, -40.0)
    assert db.non_pointees_a_archiver("2026-01-05") == (0, 0.0)


def test_fenetre_archivage_previent(db, qapp):
    from comptesbudget.ui.dialogs import ArchivesDialog
    _deux_operations(db)
    fenetre = ArchivesDialog(db)
    fenetre.date_edit.setDate(date(2026, 6, 30))
    fenetre.rafraichir()
    texte = fenetre.resume.text()
    assert "Le solde bancaire ne changera pas" in texte
    assert "1 opération non pointée" in texte
    assert "solde comptable" in texte


def test_fenetre_archivage_sans_non_pointee_reste_sobre(db, qapp):
    from comptesbudget.ui.dialogs import ArchivesDialog
    import_csv_text("Date;Libelle;Montant\n10/01/2026;POINTEE;-100,00\n", db)
    fenetre = ArchivesDialog(db)
    fenetre.date_edit.setDate(date(2026, 6, 30))
    fenetre.rafraichir()
    assert "non pointée" not in fenetre.resume.text()


# ── Sauvegarde après une reprise de données ─────────────────────────────────

def test_sauvegarde_du_jour_remplacee_sur_demande(tmp_path, monkeypatch):
    """La sauvegarde du jour d'une base vide ne doit pas rester la seule
    copie : la reprise la remplace, dans le dossier de la base."""
    base = tmp_path / "comptes.db"
    base.write_bytes(b"")
    sqlite3.connect(base).close()
    Database(str(base)).conn.close()
    avant = base.read_bytes()
    dest = utils.backup_db(str(base), dossier=str(tmp_path))
    assert os.path.dirname(dest) == str(tmp_path / "sauvegardes")

    conn = sqlite3.connect(base)
    conn.execute("INSERT INTO settings (key, value) VALUES ('essai', 'oui')")
    conn.commit()
    conn.close()

    utils.backup_db(str(base), dossier=str(tmp_path))     # déjà faite : rien
    with open(dest, "rb") as f:
        assert f.read() == avant
    utils.backup_db(str(base), dossier=str(tmp_path), remplacer=True)
    with open(dest, "rb") as f:
        assert f.read() == base.read_bytes()
    assert os.listdir(tmp_path / "sauvegardes") == [os.path.basename(dest)]


# ── Filet des erreurs imprévues ─────────────────────────────────────────────

def _erreur_reelle():
    try:
        raise RuntimeError("panne d'essai")
    except RuntimeError:
        return sys.exc_info()


def test_erreur_imprevue_notee_dans_un_fichier(tmp_path):
    chemin = app.consigner_erreur(str(tmp_path), *_erreur_reelle())
    with open(chemin, encoding="utf-8") as f:
        contenu = f.read()
    assert "RuntimeError: panne d'essai" in contenu
    assert os.path.basename(chemin) == "pecule-erreurs.log"


def test_journal_des_erreurs_ne_grossit_pas_sans_fin(tmp_path):
    chemin = tmp_path / "pecule-erreurs.log"
    chemin.write_text("x" * (app.TAILLE_MAX_JOURNAL + 1), encoding="utf-8")
    app.consigner_erreur(str(tmp_path), *_erreur_reelle())
    assert chemin.stat().st_size < app.TAILLE_MAX_JOURNAL


def test_journal_impossible_ne_fait_pas_planter(tmp_path):
    """Dossier disparu : le filet ne doit pas devenir une panne de plus."""
    assert app.consigner_erreur(str(tmp_path / "absent"),
                                *_erreur_reelle()) is None


def test_erreur_imprevue_se_dit(tmp_path, monkeypatch, qapp):
    vus = []
    monkeypatch.setattr(app, "_data_dir", lambda: str(tmp_path))
    monkeypatch.setattr(app.QMessageBox, "critical",
                        lambda *a: vus.append(a[2]))
    app.filet_erreurs(*_erreur_reelle())
    assert len(vus) == 1
    assert "pecule-erreurs.log" in vus[0]
    assert "panne d'essai" not in vus[0]      # pas de jargon à l'écran


def test_interruption_clavier_reste_silencieuse(tmp_path, monkeypatch, qapp):
    vus = []
    monkeypatch.setattr(app, "_data_dir", lambda: str(tmp_path))
    monkeypatch.setattr(app.QMessageBox, "critical",
                        lambda *a: vus.append(a))
    monkeypatch.setattr(sys, "__excepthook__", lambda *a: None)
    app.filet_erreurs(KeyboardInterrupt, KeyboardInterrupt(), None)
    assert vus == []


def test_cle_retiree_pendant_la_verification(tmp_path, monkeypatch):
    """La vérification de la copie était hors du filet : l'erreur remontait
    jusqu'au bouton, qui ne disait rien."""
    source = tmp_path / "comptes.db"
    source.write_bytes(b"donnees")
    cle = tmp_path / "cle"
    cle.mkdir()

    def lecture_impossible(_chemin):
        raise OSError(5, "Erreur d'entrée/sortie")
    monkeypatch.setattr(se, "_empreinte", lecture_impossible)
    with pytest.raises(se.SauvegardeImpossible):
        se.sauvegarder([source], cle, tmp_path / "donnees", "Pécule", "1")


# ── Seuil des budgets ───────────────────────────────────────────────────────

def test_seuil_budget_unique():
    """Budget, Bilan et Rapport disent tous « presque atteint » au même
    pourcentage : une catégorie à 82 % était orange dans l'un, verte dans
    l'autre."""
    assert constants.SEUIL_BUDGET_PROCHE == 85
    racine = os.path.dirname(constants.__file__)
    for fichier in ("ui/views/budget.py", "ui/views/bilan.py", "ui/report.py"):
        with open(os.path.join(racine, fichier), encoding="utf-8") as f:
            source = f.read()
        assert "SEUIL_BUDGET_PROCHE" in source, fichier
        assert "ratio < 80" not in source and "ratio >= 85" not in source
