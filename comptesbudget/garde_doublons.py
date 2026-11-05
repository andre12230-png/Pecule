"""Le relevé qui double des saisies faites à la main.

Le cas visé : une dépense saisie à la main, que la banque a passée un autre
jour sous un autre libellé. L'anti-doublon de l'import ne la reconnaît pas, et
le relevé crée une seconde ligne. Sur une ou deux lignes, on le signale. Sur un
relevé trop long, qui recouvre toute une période déjà saisie, c'est le solde
qui devient faux : l'import est alors annulé avant d'être enregistré.
"""
import re
from datetime import datetime
from typing import Callable, List, Set, Tuple

# À partir de ce nombre d'opérations qui ressemblent à des saisies à la main,
# un relevé recouvre sans doute une période déjà saisie. Un import normal en
# signale 0 ou 1.
SEUIL_DOUBLONS = 5

# Une saisie à la main se reconnaît à son identifiant, un UUID ; les lignes
# importées portent « date|montant|libellé#n ».
_UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-"
                   r"[0-9a-f]{12}$", re.I)


class ImportSuspect(Exception):
    """Levée dans db.batch() : l'import du fichier est entièrement annulé."""

    def __init__(self, alertes: List[str]):
        super().__init__(f"{len(alertes)} doublons possibles")
        self.alertes = alertes


def _date_fr(iso: str) -> str:
    try:
        return datetime.strptime(iso[:10], "%Y-%m-%d").strftime("%d/%m/%Y")
    except ValueError:
        return iso


def _montant_fr(montant: float) -> str:
    return f"{montant:.2f}".replace(".", ",") + " €"


def doublons_possibles(conn, compte: str, nouveaux: Set[str]) -> List[str]:
    """Les opérations `nouveaux` qui ressemblent à une saisie faite à la main :
    même montant, 4 jours d'écart au plus. Rien n'est corrigé ici."""
    if not nouveaux:
        return []
    # Les nouveaux identifiants vont dans une table temporaire (propre à
    # cette connexion, jamais écrite dans le fichier de la base). Avant, ils
    # étaient passés deux fois en paramètres de la requête : au-delà
    # d'environ 16 000 lignes, SQLite refusait et l'import entier était
    # annulé (audit du 04-11-2026, T06). Découper la liste en lots aurait
    # été faux : une nouvelle ligne d'un autre lot aurait passé pour une
    # saisie existante.
    conn.execute("CREATE TEMP TABLE IF NOT EXISTS _garde_nouveaux "
                 "(id TEXT PRIMARY KEY)")
    conn.execute("DELETE FROM _garde_nouveaux")
    conn.executemany("INSERT OR IGNORE INTO _garde_nouveaux (id) VALUES (?)",
                     ((i,) for i in nouveaux))
    requete = """
        SELECT n.date, n.libelle, n.montant, a.id, a.date, a.libelle
          FROM transactions n
          JOIN _garde_nouveaux g ON g.id = n.id
          JOIN transactions a
            ON a.compte_id = n.compte_id
           AND a.id <> n.id
           -- Cette borne de dates passe par l'index des dates : sans elle,
           -- chaque nouvelle ligne était comparée à tout le compte.
           AND a.date BETWEEN date(n.date, '-4 days')
                          AND date(n.date, '+4 days')
           AND ROUND(a.montant, 2) = ROUND(n.montant, 2)
           AND ABS(julianday(a.date) - julianday(n.date)) <= 4
         WHERE n.compte_id = ?
           AND a.id NOT IN (SELECT id FROM _garde_nouveaux)
           AND a.archivee = 0
         ORDER BY n.date"""
    alertes = []
    lignes = conn.execute(requete, (compte,)).fetchall()
    conn.execute("DELETE FROM _garde_nouveaux")
    for (d_n, lib_n, montant, id_a, d_a, lib_a) in lignes:
        if not _UUID.match(id_a or ""):
            continue
        alertes.append(
            f"doublon possible : {_montant_fr(montant)}"
            f" le {_date_fr(d_n)} « {lib_n} » (importé) et le {_date_fr(d_a)}"
            f" « {lib_a} » (saisi à la main)")
    return alertes


def _ids_du_compte(db) -> Set[str]:
    return {r[0] for r in db.conn.execute(
        "SELECT id FROM transactions WHERE compte_id = ?", (db.compte_id,))}


def importer_sous_garde(lecteur: Callable, chemin: str, db) -> Tuple:
    """Importe `chemin` et rend (résultat de l'import, alertes).

    À appeler DANS un db.batch() : c'est ce bloc qui efface l'import quand
    ImportSuspect en sort, seuil atteint."""
    avant = _ids_du_compte(db)
    resultat = lecteur(chemin, db)
    alertes = doublons_possibles(db.conn, db.compte_id,
                                 _ids_du_compte(db) - avant)
    if len(alertes) >= SEUIL_DOUBLONS:
        raise ImportSuspect(alertes)
    return resultat, alertes
