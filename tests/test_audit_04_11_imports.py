"""Audit indépendant du 04-11-2026, chantier des imports : T06 et U04.

T06 — le garde des doublons passait chaque nouvel identifiant deux fois en
paramètre de sa requête : au-delà d'environ 16 000 nouvelles lignes, SQLite
refusait (« too many SQL variables ») et l'import entier était annulé.

U04 — le compte rendu disait combien de lignes étaient illisibles, sans dire
lesquelles : il fallait comparer le fichier et le tableau pour les trouver.
"""
import uuid

from comptesbudget.database import Database
from comptesbudget.garde_doublons import doublons_possibles

# Valeurs inventées et rondes.


def _base_avec_importees(tmp_path, n):
    """Une base avec `n` opérations importées (identifiants « date|… ») et
    une saisie à la main qui ressemble à la première."""
    from datetime import date, timedelta
    db = Database(str(tmp_path / "t.db"))
    # Une ligne par jour, comme un très long historique bancaire.
    depart = date(1970, 1, 1)
    lignes = []
    for i in range(n):
        jour = (depart + timedelta(days=i)).isoformat()
        lignes.append((f"{jour}|ligne {i}#0", db.compte_id, jour,
                       f"ligne {i}", -10.0 - i))
    # La saisie à la main ressemble à la première ligne seulement.
    lignes[0] = (lignes[0][0], db.compte_id, "2026-01-01", "ligne 0", -10.0)
    db.conn.executemany(
        "INSERT INTO transactions (id, compte_id, date, libelle, montant) "
        "VALUES (?, ?, ?, ?, ?)", lignes)
    db.conn.execute(
        "INSERT INTO transactions (id, compte_id, date, libelle, montant) "
        "VALUES (?, ?, ?, ?, ?)",
        (str(uuid.uuid4()), db.compte_id, "2026-01-02", "Saisie", -10.0))
    db.conn.commit()
    return db, {ligne[0] for ligne in lignes}


# ── T06 : très gros imports ───────────────────────────────────────────

def test_garde_des_doublons_accepte_un_tres_gros_import(tmp_path):
    db, nouveaux = _base_avec_importees(tmp_path, 20_000)
    alertes = doublons_possibles(db.conn, db.compte_id, nouveaux)
    # La saisie à la main (même montant, un jour d'écart) est bien trouvée.
    assert len(alertes) == 1
    assert "saisi à la main" in alertes[0]


def test_garde_des_doublons_n_ecarte_pas_les_autres_nouvelles_lignes(tmp_path):
    """Une nouvelle ligne ne doit jamais être prise pour la « saisie » d'une
    autre nouvelle ligne : seule la vraie saisie à la main compte."""
    db, nouveaux = _base_avec_importees(tmp_path, 3)
    assert len(doublons_possibles(db.conn, db.compte_id, nouveaux)) == 1


def test_garde_des_doublons_rappele_deux_fois(tmp_path):
    """La liste de travail est vidée entre deux appels."""
    db, nouveaux = _base_avec_importees(tmp_path, 3)
    doublons_possibles(db.conn, db.compte_id, nouveaux)
    assert doublons_possibles(db.conn, db.compte_id, set()) == []
    assert len(doublons_possibles(db.conn, db.compte_id, nouveaux)) == 1


# ── U04 : lignes rejetées retrouvables ────────────────────────────────

def _csv(tmp_path, contenu, nom="releve.csv"):
    p = tmp_path / nom
    p.write_text(contenu, encoding="utf-8")
    return str(p)


def test_csv_ligne_rejetee_decrite_avec_son_motif(tmp_path):
    from comptesbudget.csv_import import import_csv
    db = Database(str(tmp_path / "t.db"))
    res = import_csv(_csv(tmp_path, "Date;Libelle;Montant\n"
                                    "05/09/2026;BOULANGERIE;-4,50\n"
                                    "le 6 sept;LIBRAIRIE;-12,00\n"
                                    "07/09/2026;PHARMACIE;douze\n"
                                    "30/09/2026;SOLDE AU 30/09;\n"), db)
    assert res.illisibles == 3
    assert len(res.rejets) == 3
    date, montant, vide = res.rejets
    assert "le 6 sept" in date and "LIBRAIRIE" in date
    assert "date illisible" in date
    assert "douze" in montant and "PHARMACIE" in montant
    assert "montant illisible" in montant
    assert "SOLDE AU 30/09" in vide and "aucun montant" in vide


def test_ofx_operation_rejetee_decrite(tmp_path):
    from comptesbudget.ofx_import import lire_ofx
    ofx = ("<OFX><STMTTRN><DTPOSTED>20260901<TRNAMT>abc"
           "<NAME>MAGASIN EXEMPLE</STMTTRN></OFX>")
    rejets = []
    operations, _, illisibles = lire_ofx(ofx, rejets)
    assert (operations, illisibles) == ([], 1)
    assert len(rejets) == 1
    assert "MAGASIN EXEMPLE" in rejets[0] and "abc" in rejets[0]
    assert "montant illisible" in rejets[0]


def test_qif_operation_rejetee_decrite():
    from comptesbudget.qif_import import lire_qif
    rejets = []
    lire_qif("!Type:Bank\nD32/13/2026\nT-10,00\nPMAGASIN X\n^\n"
             "!Type:Bank\nD01/07/2026\nTabc\nPMAGASIN Y\n^\n", rejets)
    assert len(rejets) == 2
    assert "32/13/2026" in rejets[0] and "date illisible" in rejets[0]
    assert "MAGASIN Y" in rejets[1] and "montant illisible" in rejets[1]


def test_compte_rendu_liste_les_lignes_rejetees():
    from comptesbudget.ui.main_window import texte_rejets
    rejets = [f"0{i}/09/2026 ; douze ; LIGNE {i} : montant illisible"
              for i in range(1, 8)]
    resume, detail = texte_rejets([("releve.csv", r) for r in rejets])
    # Les premières dans le message, toutes dans le détail.
    assert "LIGNE 1" in resume and "LIGNE 5" in resume
    assert "LIGNE 7" not in resume and "2 autres" in resume
    assert all(f"LIGNE {i}" in detail for i in range(1, 8))
    assert "releve.csv" in detail


def test_compte_rendu_sans_rejet():
    from comptesbudget.ui.main_window import texte_rejets
    assert texte_rejets([]) == ("", "")
