"""Pièces jointes : joindre une facture (PDF ou image) à une opération.

Le fichier est COPIÉ dans le dossier « pieces » à côté de la base : la facture
reste lisible si l'original est déplacé ou renommé. Une table `pieces_jointes`
relie chaque copie à son opération."""
from pathlib import Path

import pytest

from comptesbudget import pieces
from comptesbudget.database import Database


def _tx(**kw):
    base = {
        "id": "tx1", "date": "2026-06-23", "date_valeur": "2026-06-23",
        "libelle": "AMAZON", "libelle_op": "AMAZON", "reference": "",
        "type": "", "categorie": "Non classé", "sous_cat": "", "info": "",
        "montant": -30.00, "pointee": 0,
    }
    base.update(kw)
    return base


def _pdf(dossier: Path, nom="facture.pdf", contenu=b"%PDF-1.4 exemple"):
    f = dossier / nom
    f.write_bytes(contenu)
    return f


# ── Base de données ──────────────────────────────────────────────

def test_joindre_copie_le_fichier_et_garde_l_original(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    source = _pdf(tmp_path)
    piece_id = db.ajouter_piece("tx1", source)
    assert source.exists()                       # l'original n'est pas touché
    rows = db.pieces_de("tx1")
    assert [r["id"] for r in rows] == [piece_id]
    assert rows[0]["nom"] == "facture.pdf"
    copie = db.chemin_piece(rows[0])
    assert copie.is_file()
    assert copie.read_bytes() == source.read_bytes()
    # la copie vit dans « pieces », à côté de la base
    assert copie.parent == tmp_path / "pieces"


def test_deux_fichiers_de_meme_nom_ne_s_ecrasent_pas(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.insert_tx(_tx(id="tx2"))
    a = _pdf(tmp_path, "facture.pdf", b"AAA")
    (tmp_path / "autre").mkdir()
    b = _pdf(tmp_path / "autre", "facture.pdf", b"BBB")
    db.ajouter_piece("tx1", a)
    db.ajouter_piece("tx2", b)
    c1 = db.chemin_piece(db.pieces_de("tx1")[0])
    c2 = db.chemin_piece(db.pieces_de("tx2")[0])
    assert c1 != c2
    assert c1.read_bytes() == b"AAA" and c2.read_bytes() == b"BBB"


def test_joindre_deux_fois_le_meme_fichier_ne_fait_pas_doublon(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    source = _pdf(tmp_path)
    premier = db.ajouter_piece("tx1", source)
    second = db.ajouter_piece("tx1", source)
    assert premier == second
    assert len(db.pieces_de("tx1")) == 1


def test_une_operation_peut_avoir_plusieurs_pieces(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.ajouter_piece("tx1", _pdf(tmp_path, "a.pdf", b"1"))
    db.ajouter_piece("tx1", _pdf(tmp_path, "b.pdf", b"2"))
    assert len(db.pieces_de("tx1")) == 2
    assert db.tx_ids_avec_pieces() == {"tx1"}


def test_formats_refuses(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    exe = tmp_path / "virus.exe"
    exe.write_bytes(b"MZ")
    with pytest.raises(ValueError):
        db.ajouter_piece("tx1", exe)
    with pytest.raises(FileNotFoundError):
        db.ajouter_piece("tx1", tmp_path / "absent.pdf")
    assert db.pieces_de("tx1") == []


def test_retirer_supprime_la_ligne_et_la_copie_pas_l_original(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    source = _pdf(tmp_path)
    pid = db.ajouter_piece("tx1", source)
    copie = db.chemin_piece(db.pieces_de("tx1")[0])
    db.retirer_piece(pid)
    assert db.pieces_de("tx1") == []
    assert not copie.exists()
    assert source.exists()


def test_supprimer_puis_annuler_rend_les_pieces(tmp_path):
    """« Annuler » après une suppression doit rendre l'opération AVEC sa
    facture : les pièces ne sont donc pas effacées tout de suite."""
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.ajouter_piece("tx1", _pdf(tmp_path))
    avant = [dict(r) for r in db.list_tx()]
    db.delete_tx("tx1")
    db.restaurer_tx(avant)
    rows = db.pieces_de("tx1")
    assert len(rows) == 1
    assert db.chemin_piece(rows[0]).is_file()


def test_la_purge_retire_les_pieces_sans_operation(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.insert_tx(_tx(id="tx2"))
    db.ajouter_piece("tx1", _pdf(tmp_path, "a.pdf", b"1"))
    db.ajouter_piece("tx2", _pdf(tmp_path, "b.pdf", b"2"))
    orpheline = db.chemin_piece(db.pieces_de("tx1")[0])
    gardee = db.chemin_piece(db.pieces_de("tx2")[0])
    db.delete_tx("tx1")
    assert db.purger_pieces_orphelines() == 1
    assert not orpheline.exists()
    assert gardee.is_file()
    assert db.pieces_de("tx1") == []
    assert len(db.pieces_de("tx2")) == 1
    assert db.purger_pieces_orphelines() == 0


def test_une_base_ancienne_sans_la_table_s_ouvre(tmp_path):
    chemin = str(tmp_path / "t.db")
    db = Database(chemin)
    db.conn.execute("DROP TABLE pieces_jointes")
    db.conn.commit()
    db.conn.close()
    db2 = Database(chemin)                       # recrée la table sans bruit
    assert db2.pieces_de("rien") == []


def test_piece_manquante_sur_le_disque_est_signalee(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.ajouter_piece("tx1", _pdf(tmp_path))
    row = db.pieces_de("tx1")[0]
    db.chemin_piece(row).unlink()
    assert not db.chemin_piece(row).exists()     # l'appelant le teste


def test_un_chemin_piege_ne_sort_pas_du_dossier_pieces(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx(_tx())
    db.ajouter_piece("tx1", _pdf(tmp_path))
    row = dict(db.pieces_de("tx1")[0])
    row["fichier"] = "../../secret.txt"
    with pytest.raises(ValueError):
        db.chemin_piece(row)


# ── Lecture du nom d'un fichier de facture ───────────────────────

def test_lire_nom_amazon():
    assert pieces.lire_nom_facture("Amazon_2026-11-15_200,00EUR.pdf") == (
        "2026-11-15", 200.0)


def test_lire_nom_avec_heure_et_suffixe():
    assert pieces.lire_nom_facture("Lidl_2026-10-01_10h00_110,00EUR.pdf") == (
        "2026-10-01", 110.0)
    assert pieces.lire_nom_facture(
        "Leclerc_2025-03-25_40,00EUR_Drive.pdf") == ("2025-03-25", 40.0)


def test_lire_nom_date_avec_soulignes():
    """Date écrite « 2026_12_16 » (fichier renommé à la main, 16-12-2026) :
    elle était ignorée sans un mot, et le magasin avec elle."""
    nom = "Amazon_2026_11_20_300EUR.pdf"
    assert pieces.lire_nom_facture(nom) == ("2026-11-20", 300.0)
    assert pieces.lire_magasin(nom) == ["amazon"]
    # Avec l'heure d'un ticket, comme pour les tirets.
    assert pieces.lire_nom_facture("Lidl_2026_10_01_10h00_110,00EUR.pdf") == (
        "2026-10-01", 110.0)
    # Une date impossible reste refusée ; deux séparateurs mêlés aussi.
    assert pieces.lire_nom_facture("Amazon_2026_13_45_10,00EUR.pdf") is None
    assert pieces.lire_nom_facture("Amazon_2026-12_16_10,00EUR.pdf") is None


def test_lire_nom_inconnu():
    assert pieces.lire_nom_facture("scan0001.pdf") is None
    assert pieces.lire_nom_facture("Amazon_2026-13-45_10,00EUR.pdf") is None


# ── Suggestions ──────────────────────────────────────────────────

def _op(id_, date, montant):
    # Les factures de ces tests s'appellent « Amazon_… » : depuis le
    # 08-12-2026, le rapprochement ne propose que les opérations dont le
    # libellé porte le magasin (voir test_rapprochement_magasin.py).
    return {"id": id_, "date": date, "montant": montant, "libelle": "AMAZON"}


def test_suggestion_meme_montant_date_proche():
    ops = [_op("a", "2026-06-10", -30.00), _op("b", "2026-06-10", -12.0)]
    r = pieces.suggerer("2026-06-04", 30.00, ops, deja=set())
    assert [o["id"] for o in r] == ["a"]


def test_suggestion_ignore_les_credits_et_les_dates_lointaines():
    ops = [_op("a", "2026-06-10", 30.00),          # crédit
           _op("b", "2026-09-10", -30.00)]         # trois mois plus tard
    assert pieces.suggerer("2026-06-04", 30.00, ops, deja=set()) == []


def test_suggestion_ignore_les_operations_deja_garnies():
    ops = [_op("a", "2026-06-10", -30.00)]
    assert pieces.suggerer("2026-06-04", 30.00, ops, deja={"a"}) == []


def test_suggestion_classe_du_plus_proche_au_plus_loin():
    ops = [_op("loin", "2026-06-25", -30.00), _op("pres", "2026-06-05", -30.00)]
    r = pieces.suggerer("2026-06-04", 30.00, ops, deja=set())
    assert [o["id"] for o in r] == ["pres", "loin"]


def _rapprocher(dossier, ops, deja=frozenset()):
    """{nom du fichier: [[ids des opérations d'une proposition], …]}."""
    res = pieces.rapprocher_dossier(dossier, ops, deja=set(deja))
    return {r["fichier"].name: [[o["id"] for o in p["operations"]]
                                for p in r["propositions"]] for r in res}


def test_rapprocher_un_dossier(tmp_path):
    ops = [_op("a", "2026-06-10", -30.00), _op("b", "2026-07-02", -15.00),
           _op("c", "2026-07-03", -15.00)]
    _pdf(tmp_path, "Amazon_2026-06-04_30,00EUR.pdf")
    _pdf(tmp_path, "Amazon_2026-07-01_15,00EUR.pdf")     # deux candidats
    _pdf(tmp_path, "Amazon_2026-01-01_90,00EUR.pdf")     # aucun candidat
    _pdf(tmp_path, "scan.pdf")                           # nom illisible
    (tmp_path / "note.txt").write_text("x")
    r = _rapprocher(tmp_path, ops)
    assert r["Amazon_2026-06-04_30,00EUR.pdf"] == [["a"]]
    assert r["Amazon_2026-07-01_15,00EUR.pdf"] == [["b"], ["c"]]
    assert r["Amazon_2026-01-01_90,00EUR.pdf"] == []
    assert r["scan.pdf"] == []
    assert "note.txt" not in r


def test_un_meme_candidat_n_est_pas_propose_a_deux_factures(tmp_path):
    ops = [_op("a", "2026-06-10", -30.00)]
    _pdf(tmp_path, "Amazon_2026-06-04_30,00EUR.pdf", b"1")
    _pdf(tmp_path, "Amazon_2026-06-05_30,00EUR.pdf", b"2")
    r = _rapprocher(tmp_path, ops)
    assert sum(1 for v in r.values() if v) == 1


def test_la_date_la_plus_proche_l_emporte(tmp_path):
    """Deux factures de même montant, une seule opération : elle revient à la
    facture du même jour, pas à celle qui vient en premier dans l'ordre des
    dates."""
    ops = [_op("x", "2026-08-04", -20.00)]
    _pdf(tmp_path, "Amazon_2026-07-25_20,00EUR.pdf", b"1")
    _pdf(tmp_path, "Amazon_2026-08-04_20,00EUR.pdf", b"2")
    r = _rapprocher(tmp_path, ops)
    assert r["Amazon_2026-08-04_20,00EUR.pdf"] == [["x"]]
    assert r["Amazon_2026-07-25_20,00EUR.pdf"] == []


# ── Paiement en plusieurs fois ───────────────────────────────────

def test_paiement_en_4_fois_sans_frais(tmp_path):
    ops = [_op("e1", "2026-11-15", -50.00), _op("e2", "2026-12-15", -50.00),
           _op("e3", "2027-01-15", -50.00), _op("e4", "2027-02-15", -50.00),
           _op("autre", "2027-03-15", -50.00)]          # 5e : pas de la série
    _pdf(tmp_path, "Amazon_2026-11-15_200,00EUR.pdf")
    res = pieces.rapprocher_dossier(tmp_path, ops, deja=set())
    prop = res[0]["propositions"]
    assert [[o["id"] for o in p["operations"]] for p in prop] == [
        ["e1", "e2", "e3", "e4"]]
    assert prop[0]["genre"] == "plusieurs fois"
    assert prop[0]["frais"] == 0


def test_paiement_en_4_fois_avec_frais(tmp_path):
    """Échéances un peu plus fortes que le quart de la facture (frais du
    paiement en plusieurs fois), espacées d'environ un mois."""
    ops = [_op("e1", "2026-06-01", -25.50), _op("e2", "2026-07-03", -25.50),
           _op("e3", "2026-08-03", -25.50), _op("e4", "2026-08-29", -25.50)]
    _pdf(tmp_path, "Amazon_2026-06-01_100,00EUR.pdf")
    res = pieces.rapprocher_dossier(tmp_path, ops, deja=set())
    p = res[0]["propositions"][0]
    assert [o["id"] for o in p["operations"]] == ["e1", "e2", "e3", "e4"]
    assert p["frais"] == pytest.approx(2.00)


def test_paiement_en_3_fois(tmp_path):
    ops = [_op("e1", "2026-03-02", -40.0), _op("e2", "2026-04-02", -40.0),
           _op("e3", "2026-05-02", -40.0)]
    _pdf(tmp_path, "Amazon_2026-03-01_120,00EUR.pdf")
    assert _rapprocher(tmp_path, ops)["Amazon_2026-03-01_120,00EUR.pdf"] == [
        ["e1", "e2", "e3"]]


def test_pas_de_plusieurs_fois_si_les_echeances_manquent(tmp_path):
    """Deux débits du bon montant seulement : ce n'est pas un 4 fois complet,
    rien n'est proposé (mieux vaut joindre à la main que se tromper)."""
    ops = [_op("e1", "2026-11-15", -50.00), _op("e2", "2026-12-15", -50.00)]
    _pdf(tmp_path, "Amazon_2026-11-15_200,00EUR.pdf")
    assert _rapprocher(tmp_path, ops)["Amazon_2026-11-15_200,00EUR.pdf"] == []


def test_pas_de_plusieurs_fois_avec_des_frais_excessifs(tmp_path):
    """Un abonnement de 7 € n'est pas « 3 fois » une facture de 20 € (5 % de trop)."""
    ops = [_op("p1", "2026-08-15", -7.00), _op("p2", "2026-09-15", -7.00),
           _op("p3", "2026-10-15", -7.00)]
    _pdf(tmp_path, "Amazon_2026-08-04_20,00EUR.pdf")
    assert _rapprocher(tmp_path, ops)["Amazon_2026-08-04_20,00EUR.pdf"] == []


def test_le_montant_exact_passe_avant_le_plusieurs_fois(tmp_path):
    ops = [_op("d", "2026-06-02", -80.0), _op("e1", "2026-06-01", -20.0),
           _op("e2", "2026-07-01", -20.0), _op("e3", "2026-08-01", -20.0),
           _op("e4", "2026-09-01", -20.0)]
    _pdf(tmp_path, "Amazon_2026-06-01_80,00EUR.pdf")
    assert _rapprocher(tmp_path, ops)["Amazon_2026-06-01_80,00EUR.pdf"] == [["d"]]


# ── Factures déjà jointes ────────────────────────────────────────

def test_une_facture_deja_jointe_est_reconnue(tmp_path):
    """La facture d'un 4 fois jointe à la main à la 1re échéance.
    La fenêtre ne doit pas dire « aucune opération trouvée » mais proposer
    les 4 échéances (les 3 qui manquent seront ajoutées)."""
    ops = [_op("e1", "2026-11-15", -50.00), _op("e2", "2026-12-15", -50.00),
           _op("e3", "2027-01-15", -50.00), _op("e4", "2027-02-15", -50.00)]
    f = _pdf(tmp_path, "Amazon_2026-11-15_200,00EUR.pdf")
    jointes = {pieces.empreinte(f): {"e1"}}
    res = pieces.rapprocher_dossier(tmp_path, ops, deja={"e1"},
                                    jointes=jointes)
    assert [o["id"] for o in res[0]["propositions"][0]["operations"]] == [
        "e1", "e2", "e3", "e4"]
    assert res[0]["deja_jointe"] == {"e1"}


def test_une_facture_entierement_jointe_ne_propose_rien_de_neuf(tmp_path):
    ops = [_op("a", "2026-06-10", -30.00)]
    f = _pdf(tmp_path, "Amazon_2026-06-04_30,00EUR.pdf")
    res = pieces.rapprocher_dossier(tmp_path, ops, deja={"a"},
                                    jointes={pieces.empreinte(f): {"a"}})
    assert res[0]["deja_jointe"] == {"a"}
    assert res[0]["complete"] is True


def test_l_operation_d_une_autre_facture_reste_exclue(tmp_path):
    ops = [_op("a", "2026-06-10", -30.00)]
    _pdf(tmp_path, "Amazon_2026-06-04_30,00EUR.pdf", b"nouvelle")
    res = pieces.rapprocher_dossier(tmp_path, ops, deja={"a"},
                                    jointes={"autre-empreinte": {"a"}})
    assert res[0]["propositions"] == []
    assert res[0]["deja_jointe"] == set()


# ── Plusieurs factures payées en un seul débit ───────────────────

def test_deux_factures_du_meme_jour_en_un_debit(tmp_path):
    ops = [_op("g", "2026-07-25", -55.00)]
    _pdf(tmp_path, "Amazon_2026-07-25_35,00EUR.pdf", b"1")
    _pdf(tmp_path, "Amazon_2026-07-25_20,00EUR.pdf", b"2")
    res = pieces.rapprocher_dossier(tmp_path, ops, deja=set())
    for r in res:
        assert [[o["id"] for o in p["operations"]]
                for p in r["propositions"]] == [["g"]]
        assert r["propositions"][0]["genre"] == "groupé"
        assert len(r["propositions"][0]["avec"]) == 1     # l'autre facture


def test_achat_groupe_seulement_si_la_somme_tombe_juste(tmp_path):
    ops = [_op("g", "2026-07-25", -54.00)]
    _pdf(tmp_path, "Amazon_2026-07-25_35,00EUR.pdf", b"1")
    _pdf(tmp_path, "Amazon_2026-07-25_20,00EUR.pdf", b"2")
    assert all(v == [] for v in _rapprocher(tmp_path, ops).values())


# ── Sauvegarde externe ───────────────────────────────────────────

def test_la_sauvegarde_externe_emporte_les_pieces(tmp_path):
    from comptesbudget.sauvegarde_externe import sauvegarder
    (tmp_path / "donnees").mkdir()
    db = Database(str(tmp_path / "donnees" / "t.db"))
    db.insert_tx(_tx())
    db.ajouter_piece("tx1", _pdf(tmp_path))
    cle = tmp_path / "cle"
    cle.mkdir()
    cible, noms = sauvegarder(
        [Path(db.path)], cle, Path(db.path).parent, "Pécule", "0",
        dossiers=[Path(db.path).parent / "pieces"])
    copies = list((cible / "pieces").rglob("*.pdf"))
    assert len(copies) == 1
    assert copies[0].read_bytes() == b"%PDF-1.4 exemple"
    assert "pieces" in (cible / "LISEZMOI.txt").read_text(encoding="utf-8")


def test_la_sauvegarde_externe_sans_pieces_reste_comme_avant(tmp_path):
    from comptesbudget.sauvegarde_externe import sauvegarder
    (tmp_path / "donnees").mkdir()
    base = tmp_path / "donnees" / "t.db"
    base.write_bytes(b"x")
    cle = tmp_path / "cle"
    cle.mkdir()
    cible, noms = sauvegarder([base], cle, base.parent, "Pécule", "0")
    assert noms == ["t.db"]
    assert not (cible / "pieces").exists()
