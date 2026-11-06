"""Import : le relevé qui double des saisies faites à la main.

Un relevé trop long recouvre une période déjà saisie. Dates et libellés
diffèrent de ceux de la banque, l'anti-doublon ne reconnaît donc rien et toutes
les opérations entrent une seconde fois, déjà pointées : le solde devient faux.

Fichiers fabriqués, valeurs inventées.

    py -m pytest tests/test_garde_doublons.py
"""
import uuid

import pytest

from comptesbudget.csv_import import import_csv
from comptesbudget.database import Database
from comptesbudget.garde_doublons import (
    SEUIL_DOUBLONS, ImportSuspect, doublons_possibles, importer_sous_garde)


def _nb_operations(db):
    return db.conn.execute("SELECT count(*) FROM transactions").fetchone()[0]


def _saisir_et_ecrire_le_releve(db, tmp_path, nombre):
    """`nombre` saisies à la main déjà pointées, et le relevé de la banque qui
    décrit les mêmes dépenses un jour plus tard, sous un autre libellé.

    Des achats PAR CARTE : depuis le 06-11-2026, une saisie hors carte passée
    à la banque un autre jour est rapprochée de sa ligne du relevé
    (tests/test_saisie_decalee.py) et n'entre plus en double. Le garde-fou
    reste le filet des achats par carte et des cas ambigus."""
    releve = "Date;Libelle;Montant\n"
    for i in range(1, nombre + 1):
        montant = 10.0 + i
        jour = f"2026-03-{2 * i:02d}"
        db.conn.execute(
            "INSERT INTO transactions (id, compte_id, date, date_valeur, "
            "libelle, montant, pointee, type) "
            "VALUES (?, ?, ?, ?, ?, ?, 1, 'Carte bancaire')",
            (str(uuid.uuid4()), db.compte_id, jour, jour, f"Saisie {i}",
             -montant))
        releve += (f"{2 * i + 1:02d}/03/2026;MAGASIN {i};"
                   f"-{montant:.2f}\n".replace(".", ","))
    db.conn.commit()
    chemin = tmp_path / "releve.csv"
    chemin.write_text(releve, encoding="utf-8")
    return str(chemin)


@pytest.fixture
def db(tmp_path):
    return Database(str(tmp_path / "t.db"))


@pytest.fixture
def fenetre(qapp, db, monkeypatch):
    """La vraie fenêtre, ses messages et sa question capturés."""
    from PySide6.QtWidgets import QMessageBox

    from comptesbudget.ui import main_window
    fen = main_window.MainWindow(db)
    fen.messages, fen.questions, fen.reponse = [], [], False
    for nom in ("warning", "information"):
        monkeypatch.setattr(
            QMessageBox, nom,
            lambda parent, titre, texte, *a, **k: fen.messages.append(texte))

    def repondre(parent, titre, question, action, *a, **k):
        fen.questions.append((question, action, k))
        return fen.reponse
    monkeypatch.setattr(main_window, "confirmer", repondre)
    monkeypatch.setattr(fen, "proposer_recul_depart", lambda: None)
    monkeypatch.setattr(fen, "_solde_jamais_donne", lambda: False)
    return fen


# ── Le calcul ─────────────────────────────────────────────────────────────

def test_une_alerte_nomme_les_deux_operations(db, tmp_path):
    chemin = _saisir_et_ecrire_le_releve(db, tmp_path, 1)
    avant = {r[0] for r in db.conn.execute("SELECT id FROM transactions")}
    import_csv(chemin, db)
    apres = {r[0] for r in db.conn.execute("SELECT id FROM transactions")}
    alertes = doublons_possibles(db.conn, db.compte_id, apres - avant)
    assert len(alertes) == 1
    assert "-11,00 €" in alertes[0]
    assert "03/03/2026" in alertes[0] and "02/03/2026" in alertes[0]


def test_sous_le_seuil_l_import_passe(db, tmp_path):
    chemin = _saisir_et_ecrire_le_releve(db, tmp_path, SEUIL_DOUBLONS - 1)
    with db.batch():
        res, alertes = importer_sous_garde(import_csv, chemin, db)
    assert res.importees == SEUIL_DOUBLONS - 1
    assert len(alertes) == SEUIL_DOUBLONS - 1
    assert _nb_operations(db) == 2 * (SEUIL_DOUBLONS - 1)


def test_au_seuil_tout_est_annule(db, tmp_path):
    chemin = _saisir_et_ecrire_le_releve(db, tmp_path, SEUIL_DOUBLONS)
    with pytest.raises(ImportSuspect) as suspect:
        with db.batch():
            importer_sous_garde(import_csv, chemin, db)
    assert len(suspect.value.alertes) == SEUIL_DOUBLONS
    assert _nb_operations(db) == SEUIL_DOUBLONS


# ── Le bouton Importer ────────────────────────────────────────────────────

def test_repondre_non_ne_change_rien(fenetre, db, tmp_path):
    chemin = _saisir_et_ecrire_le_releve(db, tmp_path, SEUIL_DOUBLONS)
    fenetre._import_files([chemin])
    assert len(fenetre.questions) == 1
    assert _nb_operations(db) == SEUIL_DOUBLONS
    texte = "\n".join(fenetre.messages)
    assert "releve.csv" in texte and "n'a pas été importé" in texte


def test_la_reponse_par_defaut_est_de_ne_pas_importer(fenetre, db, tmp_path):
    fenetre._import_files([
        _saisir_et_ecrire_le_releve(db, tmp_path, SEUIL_DOUBLONS)])
    question, action, options = fenetre.questions[0]
    assert not options.get("action_par_defaut")
    assert f"{SEUIL_DOUBLONS} opérations" in question
    assert "quand même" in action


def test_annuler_n_invite_pas_a_signaler_un_format_inconnu(
        fenetre, db, tmp_path):
    """Annulé n'est pas illisible : le fichier a bien été lu."""
    from comptesbudget.csv_import import INVITATION_FORMAT
    fenetre._import_files([
        _saisir_et_ecrire_le_releve(db, tmp_path, SEUIL_DOUBLONS)])
    texte = "\n".join(fenetre.messages)
    assert INVITATION_FORMAT not in texte
    assert "n'a pu être lue" not in texte


def test_repondre_oui_importe(fenetre, db, tmp_path):
    fenetre.reponse = True
    fenetre._import_files([
        _saisir_et_ecrire_le_releve(db, tmp_path, SEUIL_DOUBLONS)])
    assert _nb_operations(db) == 2 * SEUIL_DOUBLONS
    assert "n'a pas été importé" not in "\n".join(fenetre.messages)


def test_un_import_normal_ne_pose_pas_de_question(fenetre, db, tmp_path):
    fenetre._import_files([
        _saisir_et_ecrire_le_releve(db, tmp_path, SEUIL_DOUBLONS - 1)])
    assert fenetre.questions == []


def test_sous_le_seuil_le_compte_rendu_signale_les_doublons(
        fenetre, db, tmp_path):
    fenetre._import_files([_saisir_et_ecrire_le_releve(db, tmp_path, 1)])
    texte = "\n".join(fenetre.messages)
    assert "doublon possible" in texte
    assert "-11,00 €" in texte


def test_un_fichier_annule_n_empeche_pas_les_autres(fenetre, db, tmp_path):
    suspect = _saisir_et_ecrire_le_releve(db, tmp_path, SEUIL_DOUBLONS)
    autre = tmp_path / "autre.csv"
    autre.write_text("Date;Libelle;Montant\n05/09/2026;BOULANGERIE;-2,50\n",
                     encoding="utf-8")
    fenetre._import_files([suspect, str(autre)])
    assert _nb_operations(db) == SEUIL_DOUBLONS + 1
