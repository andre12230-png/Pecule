"""Factures jointes : la réserve des copies retirées, et l'export / la fusion.

Décisions de l'auteur du 08-12-2026 :
- une facture retirée (ou dont l'opération est supprimée) n'est plus effacée :
  sa copie part dans la réserve « pieces/retirees », gardée environ 13 mois,
  autant que la plus vieille sauvegarde automatique. Une sauvegarde du jour
  remise en place retrouve ainsi ses factures ;
- l'export vers une autre installation emporte les factures DANS le même
  fichier .json (contenu encodé en base64) ; la fusion les ajoute, sans
  jamais retirer ni remplacer une facture déjà présente sur le poste."""
import base64
import json
import os
import shutil
import time

import pytest

from comptesbudget.database import Database, JOURS_RESERVE_PIECES
from comptesbudget.sync import db_snapshot, merge_remote_into_db, verifier_export
from comptesbudget.utils import backup_db


def _tx(**kw):
    base = {
        "id": "tx1", "date": "2026-06-23", "date_valeur": "2026-06-23",
        "libelle": "BOUTIQUE", "libelle_op": "BOUTIQUE", "reference": "",
        "type": "", "categorie": "Non classé", "sous_cat": "", "info": "",
        "montant": -30.00, "pointee": 0,
    }
    base.update(kw)
    return base


def _pdf(dossier, nom="facture.pdf", contenu=b"%PDF-1.4 exemple"):
    f = dossier / nom
    f.write_bytes(contenu)
    return f


def _base(dossier, nom="comptes.db"):
    dossier.mkdir(parents=True, exist_ok=True)
    return Database(str(dossier / nom))


def _export(db):
    """Le snapshot tel qu'il revient d'un fichier : passé par JSON."""
    return json.loads(json.dumps(db_snapshot(db), default=str))


# ── La réserve ───────────────────────────────────────────────────

def test_retirer_range_la_copie_dans_la_reserve(tmp_path):
    db = _base(tmp_path / "donnees")
    db.insert_tx(_tx())
    source = _pdf(tmp_path)
    pid = db.ajouter_piece("tx1", source)
    copie = db.chemin_piece(db.pieces_de("tx1")[0])
    db.retirer_piece(pid)
    assert db.pieces_de("tx1") == []
    assert not copie.exists()
    rangee = db.dossier_reserve_pieces() / copie.name
    assert rangee.read_bytes() == b"%PDF-1.4 exemple"
    assert source.exists()                      # l'original n'est pas touché


def test_la_purge_des_orphelines_passe_aussi_par_la_reserve(tmp_path):
    db = _base(tmp_path / "donnees")
    db.insert_tx(_tx())
    db.ajouter_piece("tx1", _pdf(tmp_path))
    copie = db.chemin_piece(db.pieces_de("tx1")[0])
    db.delete_tx("tx1")
    assert db.purger_pieces_orphelines() == 1
    assert not copie.exists()
    assert (db.dossier_reserve_pieces() / copie.name).is_file()


def test_une_sauvegarde_du_jour_remise_retrouve_ses_factures(tmp_path):
    """Scénario complet : sauvegarde du jour, facture retirée, puis la
    sauvegarde est recopiée à la place de la base (comme le dit la notice)."""
    donnees = tmp_path / "donnees"
    db = _base(donnees)
    db.insert_tx(_tx())
    pid = db.ajouter_piece("tx1", _pdf(tmp_path))
    nom_copie = db.chemin_piece(db.pieces_de("tx1")[0]).name
    db.conn.commit()
    sauvegarde = backup_db(db.path, dossier=str(donnees))
    db.retirer_piece(pid)
    db.conn.close()

    shutil.copy2(sauvegarde, donnees / "comptes.db")
    db = Database(str(donnees / "comptes.db"))
    assert db.remettre_pieces_de_la_reserve() == 1
    rows = db.pieces_de("tx1")
    assert len(rows) == 1
    assert db.chemin_piece(rows[0]).read_bytes() == b"%PDF-1.4 exemple"
    assert not (db.dossier_reserve_pieces() / nom_copie).exists()
    assert db.remettre_pieces_de_la_reserve() == 0      # rien de plus


def test_la_reserve_garde_ses_copies_environ_13_mois(tmp_path):
    db = _base(tmp_path / "donnees")
    reserve = db.dossier_reserve_pieces()
    reserve.mkdir(parents=True)
    maintenant = time.time()
    jeune = reserve / "aaaaaaaa_jeune.pdf"
    vieille = reserve / "bbbbbbbb_vieille.pdf"
    for f, jours in ((jeune, JOURS_RESERVE_PIECES - 1),
                     (vieille, JOURS_RESERVE_PIECES + 1)):
        f.write_bytes(b"x")
        os.utime(f, (maintenant - jours * 86400,) * 2)
    assert JOURS_RESERVE_PIECES >= 13 * 30       # au moins la plus vieille sauvegarde
    assert db.vider_reserve_ancienne() == 1
    assert jeune.exists()
    assert not vieille.exists()


def test_retirer_date_la_copie_du_jour_du_retrait(tmp_path):
    """Le délai de 13 mois compte à partir du retrait, pas de l'ajout : une
    facture jointe il y a deux ans puis retirée aujourd'hui est gardée."""
    db = _base(tmp_path / "donnees")
    db.insert_tx(_tx())
    pid = db.ajouter_piece("tx1", _pdf(tmp_path))
    copie = db.chemin_piece(db.pieces_de("tx1")[0])
    il_y_a_deux_ans = time.time() - 730 * 86400
    os.utime(copie, (il_y_a_deux_ans,) * 2)
    db.retirer_piece(pid)
    assert db.vider_reserve_ancienne() == 0
    assert (db.dossier_reserve_pieces() / copie.name).is_file()


# ── Export ───────────────────────────────────────────────────────

def test_l_export_emporte_les_factures(tmp_path):
    db = _base(tmp_path / "a")
    db.insert_tx(_tx())
    db.ajouter_piece("tx1", _pdf(tmp_path, "Ticket_2026-06-23.pdf", b"contenu"))
    snap = _export(db)
    assert len(snap["pieces_jointes"]) == 1
    p = snap["pieces_jointes"][0]
    assert p["tx_id"] == "tx1"
    assert p["nom"] == "Ticket_2026-06-23.pdf"
    assert base64.b64decode(p["contenu"]) == b"contenu"
    assert "fichier" not in p              # le nom local ne voyage pas


def test_une_copie_absente_du_disque_n_empeche_pas_l_export(tmp_path):
    db = _base(tmp_path / "a")
    db.insert_tx(_tx())
    db.ajouter_piece("tx1", _pdf(tmp_path))
    db.chemin_piece(db.pieces_de("tx1")[0]).unlink()
    assert _export(db)["pieces_jointes"] == []


# ── Fusion ───────────────────────────────────────────────────────

def _base_avec_facture(tmp_path, contenu=b"%PDF-1.4 exemple"):
    a = _base(tmp_path / "a")
    a.insert_tx(_tx(updated_at="2026-06-23T10:00:00Z"))
    a.ajouter_piece("tx1", _pdf(tmp_path, "facture.pdf", contenu))
    return a


def test_la_fusion_dans_une_base_neuve_rend_les_factures(tmp_path):
    snap = _export(_base_avec_facture(tmp_path))
    b = _base(tmp_path / "b")
    stats = merge_remote_into_db(b, snap)
    assert stats["pieces_ajoutees"] == 1
    rows = b.pieces_de("tx1")
    assert len(rows) == 1
    assert rows[0]["nom"] == "facture.pdf"
    assert b.chemin_piece(rows[0]).read_bytes() == b"%PDF-1.4 exemple"
    assert b.chemin_piece(rows[0]).parent == b.dossier_pieces().resolve()


def test_fusionner_deux_fois_n_ajoute_pas_de_doublon(tmp_path):
    snap = _export(_base_avec_facture(tmp_path))
    b = _base(tmp_path / "b")
    merge_remote_into_db(b, snap)
    stats = merge_remote_into_db(b, snap)
    assert stats["pieces_ajoutees"] == 0
    assert len(b.pieces_de("tx1")) == 1
    assert len(list(b.dossier_pieces().glob("*.pdf"))) == 1


def test_la_meme_facture_deja_jointe_ici_n_est_pas_doublee(tmp_path):
    """Même contenu déjà joint à la même opération (sous un autre id) :
    rien à ajouter."""
    snap = _export(_base_avec_facture(tmp_path))
    b = _base(tmp_path / "b")
    b.insert_tx(_tx(updated_at="2026-06-23T10:00:00Z"))
    autre = tmp_path / "ailleurs"
    autre.mkdir()
    b.ajouter_piece("tx1", _pdf(autre, "autre-nom.pdf"))
    assert merge_remote_into_db(b, snap)["pieces_ajoutees"] == 0
    assert len(b.pieces_de("tx1")) == 1


def test_la_fusion_ne_retire_aucune_facture_du_poste(tmp_path):
    a = _base(tmp_path / "a")
    a.insert_tx(_tx(updated_at="2026-06-23T10:00:00Z"))
    snap = _export(a)                               # sans aucune facture
    b = _base(tmp_path / "b")
    b.insert_tx(_tx(updated_at="2026-06-23T10:00:00Z"))
    b.ajouter_piece("tx1", _pdf(tmp_path, "locale.pdf", b"locale"))
    merge_remote_into_db(b, snap)
    rows = b.pieces_de("tx1")
    assert [r["nom"] for r in rows] == ["locale.pdf"]
    assert b.chemin_piece(rows[0]).is_file()


def test_une_facture_dont_l_operation_manque_est_laissee(tmp_path):
    snap = _export(_base_avec_facture(tmp_path))
    snap["transactions"] = []                       # opération absente
    b = _base(tmp_path / "b")
    assert merge_remote_into_db(b, snap)["pieces_ajoutees"] == 0
    assert not b.dossier_pieces().exists() or \
        not any(b.dossier_pieces().iterdir())


def test_une_facture_abimee_fait_refuser_tout_le_fichier(tmp_path):
    snap = _export(_base_avec_facture(tmp_path))
    snap["pieces_jointes"][0]["contenu"] = base64.b64encode(
        b"autre chose").decode()                    # l'empreinte ne colle plus
    assert verifier_export(snap) is not None
    b = _base(tmp_path / "b")
    with pytest.raises(ValueError):
        merge_remote_into_db(b, snap)
    assert b.list_tx_all() == []                    # rien n'a été écrit
    assert not b.dossier_pieces().exists()


@pytest.mark.parametrize("champ, valeur", [
    ("contenu", "pas du base64 !"),
    ("contenu", None),
    ("nom", "programme.exe"),
    ("empreinte", 12),
    ("tx_id", None),
])
def test_une_partie_factures_mal_formee_est_refusee(tmp_path, champ, valeur):
    snap = _export(_base_avec_facture(tmp_path))
    snap["pieces_jointes"][0][champ] = valeur
    raison = verifier_export(snap)
    assert raison is not None
    assert "pieces_jointes" in raison


def test_un_nom_piege_reste_dans_le_dossier_pieces(tmp_path):
    snap = _export(_base_avec_facture(tmp_path))
    snap["pieces_jointes"][0]["nom"] = "..\\..\\piege.pdf"
    b = _base(tmp_path / "b")
    merge_remote_into_db(b, snap)
    row = b.pieces_de("tx1")[0]
    assert b.chemin_piece(row).parent == b.dossier_pieces().resolve()
    assert not (tmp_path / "piege.pdf").exists()


def test_une_fusion_ratee_n_abandonne_aucun_fichier(tmp_path, monkeypatch):
    """Tout ou rien : si la fusion échoue après l'écriture des factures, leurs
    copies sont retirées avec le reste."""
    snap = _export(_base_avec_facture(tmp_path))
    b = _base(tmp_path / "b")
    import comptesbudget.sync as sync

    def panne(*a, **k):
        raise RuntimeError("panne simulée")
    monkeypatch.setattr(sync, "_fusionner_reglages_partages", panne)
    with pytest.raises(RuntimeError):
        merge_remote_into_db(b, snap)
    assert b.pieces_de("tx1") == []
    assert not any(b.dossier_pieces().glob("*.pdf"))


def test_un_export_d_avant_sans_factures_reste_accepte(tmp_path):
    snap = _export(_base_avec_facture(tmp_path))
    del snap["pieces_jointes"]
    b = _base(tmp_path / "b")
    stats = merge_remote_into_db(b, snap)
    assert stats["pieces_ajoutees"] == 0
    assert len(b.list_tx_all()) == 1
