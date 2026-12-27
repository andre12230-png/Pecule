"""Accès à la base de données SQLite."""
import json
import os
import shutil
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from . import pieces
from .constants import CATEGORIES_DEFAUT, CATEGORIES_NON_MASQUABLES, DB_PATH
from .recurring import dates_sautees
from .utils import _now_iso

# Une facture retirée (ou dont l'opération est supprimée) n'est pas effacée :
# sa copie part dans la réserve « pieces/retirees » et y reste ce nombre de
# jours, soit un peu plus de 13 mois. C'est la durée de la plus vieille
# sauvegarde automatique gardée (la première de chacun des 12 derniers mois) :
# une sauvegarde remise en place retrouve ainsi ses factures (décision de
# l'auteur du 08-12-2026).
JOURS_RESERVE_PIECES = 400

def _lendemain(date_iso: str) -> str:
    """Jour suivant une date « AAAA-MM-JJ » (la coupure est incluse dans
    l'archive, le compte reprend donc le lendemain)."""
    try:
        d = datetime.strptime(date_iso, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return date_iso
    return (d + timedelta(days=1)).strftime("%Y-%m-%d")


def date_depart_par_defaut() -> str:
    """Date de départ proposée à une base NEUVE : le 1er janvier de l'année en
    cours. Elle était figée à « 2025-01-01 » dans le code, ce qui proposait en
    2026 une date vieille de vingt mois à qui découvrait le logiciel. Les
    bases déjà réglées ne sont jamais touchées."""
    return f"{datetime.now().year}-01-01"


class Database:
    def __init__(self, path: str = DB_PATH, compte_id: str = None):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._in_batch = False
        # Compte de travail. Depuis la 1.24.0 l'application gère plusieurs
        # comptes bancaires : les opérations, budgets et récurrences lus ou
        # écrits ici ne concernent QUE ce compte. Les règles automatiques,
        # les catégories et les libellés restent communs à tous les comptes.
        self.compte_id = None
        # Les opérations archivées sont écartées des listes tant que ce
        # drapeau est faux (cf. la section « Archives » plus bas).
        self.voir_archives = False
        self._init_schema()
        self._select_compte_initial(compte_id)
        self._init_defaults()

    def rouvrir(self):
        """Relit le fichier de base après qu'il a été remplacé sur le disque.

        Sert à reprendre un `comptes.db` existant sans redémarrer : les vues
        gardent toutes le même objet Database, il suffit donc de rebrancher
        sa connexion. L'appelant referme la connexion avant de recopier le
        fichier — Windows refuse d'écraser un fichier encore ouvert."""
        try:
            self.conn.close()
        except sqlite3.Error:
            pass
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._in_batch = False
        self.voir_archives = False
        self._init_schema()          # migre le fichier repris s'il est ancien
        self._select_compte_initial()
        self._init_defaults()

    def est_vide(self) -> bool:
        """Vrai si l'utilisateur n'a encore rien saisi ni importé, nulle part.

        On regarde TOUS les comptes et les archives comprises : la question
        posée est « cette installation a-t-elle déjà servi ? ». Un solde de
        départ renseigné suffit à répondre oui."""
        for table in ("transactions", "rules", "recurring", "budgets"):
            if self.conn.execute(f"SELECT 1 FROM {table} LIMIT 1").fetchone():
                return False
        soldes = self.conn.execute(
            "SELECT 1 FROM comptes WHERE solde_initial IS NOT NULL LIMIT 1")
        return soldes.fetchone() is None

    # ── Transaction groupée ─────────────────────────────────────────
    @contextmanager
    def batch(self):
        """Groupe plusieurs écritures en UNE seule transaction.

        Sans cela, chaque insertion/mise à jour écrit physiquement sur le
        disque (commit) : un import de 300 lignes = 300 écritures, d'où la
        lenteur des opérations en masse. À l'intérieur d'un `with db.batch():`,
        les commits intermédiaires sont suspendus ; tout est validé d'un coup
        à la sortie — et rien n'est enregistré si une erreur survient
        (tout-ou-rien). Les appels imbriqués sont tolérés (sans effet)."""
        if self._in_batch:
            yield
            return
        self._in_batch = True
        try:
            yield
            self.conn.commit()
        except BaseException:
            self.conn.rollback()
            raise
        finally:
            self._in_batch = False

    def _commit(self):
        """Commit immédiat, sauf à l'intérieur d'un batch()."""
        if not self._in_batch:
            self.conn.commit()

    def _init_defaults(self):
        """Valeurs par défaut au premier lancement.

        Le solde de départ n'est volontairement PAS pré-rempli : il est propre
        à chaque utilisateur et lui est demandé au premier lancement
        (cf. MainWindow._maybe_prompt_initial_setup). Tant qu'il n'est pas
        renseigné, il est traité comme 0 par les calculs de solde."""
        if not self.get_setting("initial_date"):
            self.set_setting("initial_date", date_depart_par_defaut())

    def _init_schema(self):
        c = self.conn.cursor()
        c.executescript("""
        -- Comptes bancaires suivis (multicomptes depuis la 1.24.0).
        -- Le solde et la date de départ sont propres à chaque compte.
        CREATE TABLE IF NOT EXISTS comptes (
            id            TEXT PRIMARY KEY,
            nom           TEXT NOT NULL,
            -- NULL = solde de départ jamais renseigné (à ne pas confondre
            -- avec un solde de zéro : l'invite du premier lancement s'appuie
            -- sur cette distinction).
            solde_initial REAL,
            date_initiale TEXT NOT NULL DEFAULT '2025-01-01',
            ordre         INTEGER NOT NULL DEFAULT 0,
            updated_at    TEXT
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id            TEXT PRIMARY KEY,
            date          TEXT NOT NULL,        -- YYYY-MM-DD
            date_valeur   TEXT,
            libelle       TEXT NOT NULL DEFAULT '',
            libelle_op    TEXT NOT NULL DEFAULT '',
            reference     TEXT NOT NULL DEFAULT '',
            type          TEXT NOT NULL DEFAULT '',
            categorie     TEXT NOT NULL DEFAULT 'Non classé',
            sous_cat      TEXT NOT NULL DEFAULT '',
            info          TEXT NOT NULL DEFAULT '',
            montant       REAL NOT NULL,
            pointee       INTEGER NOT NULL DEFAULT 0,
            -- Échéance saisie d'avance (« Générer les échéances du mois ») :
            -- attendue mais pas encore passée en banque. Sert à la rattacher
            -- à la ligne du relevé lors de l'import, même si la banque la
            -- passe un autre jour. Repasse à 0 dès qu'elle est rapprochée.
            prevue        INTEGER NOT NULL DEFAULT 0
        );
        CREATE INDEX IF NOT EXISTS idx_tx_date ON transactions(date);
        CREATE INDEX IF NOT EXISTS idx_tx_cat  ON transactions(categorie);

        CREATE TABLE IF NOT EXISTS budgets (
            categorie TEXT PRIMARY KEY,
            montant   REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS rules (
            id            TEXT PRIMARY KEY,
            pattern       TEXT NOT NULL,
            amount        REAL,
            categorie     TEXT NOT NULL DEFAULT '',
            sous_cat      TEXT NOT NULL DEFAULT '',
            no_overwrite  INTEGER NOT NULL DEFAULT 0,
            created_at    TEXT NOT NULL DEFAULT (date('now'))
        );

        CREATE TABLE IF NOT EXISTS recurring (
            id          TEXT PRIMARY KEY,
            libelle     TEXT NOT NULL,
            montant     REAL NOT NULL,
            categorie   TEXT NOT NULL DEFAULT '',
            sous_cat    TEXT NOT NULL DEFAULT '',
            type        TEXT NOT NULL DEFAULT '',
            frequency   TEXT NOT NULL,           -- monthly / weekly / etc.
            day_of_month INTEGER,
            start_date  TEXT NOT NULL,
            end_date    TEXT,
            actif       INTEGER NOT NULL DEFAULT 1,
            -- Dates sautées (« pas ce mois-ci »), AAAA-MM-JJ séparées par des
            -- virgules (1.41.26).
            sautees     TEXT NOT NULL DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS settings (
            key   TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        -- Pièces jointes (factures, tickets) liées à une opération. Le fichier
        -- lui-même est COPIÉ dans le dossier « pieces » à côté de la base ;
        -- `fichier` est son nom dans ce dossier (jamais un chemin complet).
        CREATE TABLE IF NOT EXISTS pieces_jointes (
            id         TEXT PRIMARY KEY,
            tx_id      TEXT NOT NULL,
            nom        TEXT NOT NULL,        -- nom d'origine, affiché
            fichier    TEXT NOT NULL,        -- nom de la copie dans « pieces »
            empreinte  TEXT NOT NULL DEFAULT '',
            ajoute_le  TEXT NOT NULL DEFAULT '',
            updated_at TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_pieces_tx ON pieces_jointes(tx_id);

        -- Pierres tombales : suppressions à propager lors de la synchronisation.
        CREATE TABLE IF NOT EXISTS deletions (
            entity     TEXT NOT NULL,   -- 'transactions' | 'rules' | 'recurring'
            id         TEXT NOT NULL,
            deleted_at TEXT NOT NULL,
            PRIMARY KEY (entity, id)
        );
        """)
        self.conn.commit()
        self._migrate_sync()
        self._migrate_prevue()
        self._migrate_comptes()
        self._migrate_archives()
        self._migrate_sautees()
        self._migrate_virement()
        self._migrate_parts()

    # ── Ventilation d'une opération (branche d'essai, 20-11-2026) ────
    # Une opération « mère » (par exemple un ticket de 100 €) peut être
    # répartie entre plusieurs catégories (70 € Alimentation, 30 € Maison).
    # La mère ne change pas : elle garde son montant total, sa date, son
    # pointage, et c'est toujours elle qui est comparée aux relevés à
    # l'import (pas de doublon possible). Les parts vivent à côté, dans
    # leur propre table.
    #
    # Pas de clé étrangère « ON DELETE CASCADE » vers transactions : le
    # bouton « Annuler » d'une suppression réécrit l'opération par INSERT OR
    # REPLACE, ce qui effacerait ses parts sans prévenir. Les parts sont donc
    # supprimées explicitement, dans delete_tx.

    def _migrate_parts(self):
        """Ajoute la table des parts aux bases qui ne l'ont pas encore. Les
        opérations existantes ne sont pas touchées : aucune n'est ventilée."""
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS parts_operation (
            id         TEXT PRIMARY KEY,
            tx_id      TEXT NOT NULL,          -- l'opération mère
            rang       INTEGER NOT NULL,       -- ordre d'affichage (0, 1, 2…)
            categorie  TEXT NOT NULL DEFAULT 'Non classé',
            sous_cat   TEXT NOT NULL DEFAULT '',
            montant    REAL NOT NULL,          -- même signe que la mère
            note       TEXT NOT NULL DEFAULT '',
            updated_at TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_parts_tx ON parts_operation(tx_id);
        """)
        self.conn.commit()

    def parts_de(self, tx_id: str) -> list[dict]:
        """Les parts d'une opération, dans l'ordre ; liste vide si elle
        n'est pas ventilée."""
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM parts_operation WHERE tx_id = ? ORDER BY rang",
            (tx_id,))]

    def ids_ventilees(self) -> set[str]:
        """Identifiants de toutes les opérations ventilées."""
        return {r[0] for r in self.conn.execute(
            "SELECT DISTINCT tx_id FROM parts_operation")}

    def parts_par_operation(self) -> dict[str, list[dict]]:
        """Toutes les parts, rangées par opération : {tx_id: [parts]}."""
        parts: dict[str, list[dict]] = {}
        for r in self.conn.execute(
                "SELECT * FROM parts_operation ORDER BY tx_id, rang"):
            parts.setdefault(r["tx_id"], []).append(dict(r))
        return parts

    def deplier(self, txs: list[dict]) -> list[dict]:
        """Rend la liste `txs` où chaque opération ventilée est remplacée par
        ses parts. Sert aux calculs PAR CATÉGORIE (Budget, Catégories,
        Bilan, rapport) ; le total de la liste ne change pas.

        Une part est une copie de sa mère (même date, même libellé, même
        identifiant : un double-clic ouvre l'opération entière) dont la
        catégorie, la sous-catégorie et le montant sont ceux de la part.
        La clé « part_de » la signale."""
        parts = self.parts_par_operation()
        if not parts:
            return list(txs)
        resultat = []
        for t in txs:
            for p in parts.get(t["id"], ()):
                resultat.append({**t, "categorie": p["categorie"],
                                 "sous_cat": p["sous_cat"],
                                 "montant": p["montant"], "part_de": t["id"],
                                 "part_id": p["id"]})
            if t["id"] not in parts:
                resultat.append(t)
        return resultat

    def changer_classement(self, ligne: dict, fields: dict):
        """Change la catégorie et/ou la sous-catégorie d'une ligne de la liste
        dépliée : la part si c'en est une, l'opération sinon.

        Sert aux RENOMMAGES en masse (Recatégoriser, sous-catégories,
        nettoyage des noms), qui doivent atteindre les parts aussi. Sur une
        part, seuls la catégorie et la sous-catégorie changent : un montant
        casserait la somme, et une part ne peut pas être exclue."""
        if not ligne.get("part_de"):
            self.update_tx(ligne["id"], fields)
            return
        if set(fields) - {"categorie", "sous_cat"}:
            raise ValueError("Seules la catégorie et la sous-catégorie d'une "
                             "part peuvent changer ici.")
        if fields.get("categorie") == "Transaction exclue":
            raise ValueError("Une part ne peut pas être une « Transaction "
                             "exclue » : excluez l'opération entière.")
        sets = ", ".join(f"{k} = :{k}" for k in fields)
        self.conn.execute(
            f"UPDATE parts_operation SET {sets}, updated_at = :maj WHERE id = :id",
            {**fields, "maj": _now_iso(), "id": ligne["part_id"]})
        self._operation_modifiee(ligne["part_de"])
        self._commit()

    def list_tx_deplie(self) -> list[dict]:
        """Les opérations de list_tx, ventilations dépliées en parts."""
        return self.deplier([dict(r) for r in self.list_tx()])

    def enregistrer_parts(self, tx_id: str, parts: list[dict]):
        """Remplace les parts d'une opération par `parts`.

        Chaque part est un dictionnaire {categorie, sous_cat, montant, note}.
        Une liste vide annule la ventilation. Refusé (ValueError, rien
        n'est écrit) si l'opération n'existe pas, s'il n'y a qu'une part, ou
        si la somme des parts ne fait pas le montant de l'opération au
        centime près."""
        mere = self.conn.execute("SELECT montant FROM transactions WHERE id = ?",
                                 (tx_id,)).fetchone()
        if mere is None:
            raise ValueError("Opération introuvable.")
        if len(parts) == 1:
            raise ValueError("Une ventilation compte au moins deux parts.")
        if any(p.get("categorie") == "Transaction exclue" for p in parts):
            # Exclure retire l'opération du solde : cela vaut pour toute
            # l'opération, jamais pour une part.
            raise ValueError("Une part ne peut pas être une « Transaction "
                             "exclue » : excluez l'opération entière.")
        if parts:
            # Comparaison en centimes : 0,1 + 0,2 ne fait pas exactement 0,3
            # pour l'ordinateur.
            somme = sum(round(p["montant"] * 100) for p in parts)
            if somme != round(mere["montant"] * 100):
                raise ValueError(
                    "La somme des parts doit être égale au montant de l'opération.")
        with self.batch():
            self._ecrire_parts(tx_id, [{k: v for k, v in p.items() if k != "id"}
                                       for p in parts])
            self._operation_modifiee(tx_id)

    def _ecrire_parts(self, tx_id: str, parts: list[dict]) -> None:
        """Remplace les parts d'une opération, sans contrôle (l'appelant a
        vérifié). Une part qui porte déjà un identifiant le garde (retour
        d'« Annuler », fusion d'un export) ; sinon elle en reçoit un neuf."""
        maintenant = _now_iso()
        self.conn.execute("DELETE FROM parts_operation WHERE tx_id = ?", (tx_id,))
        for rang, p in enumerate(parts):
            self.conn.execute(
                "INSERT OR REPLACE INTO parts_operation (id, tx_id, rang, "
                "categorie, sous_cat, montant, note, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (p.get("id") or str(uuid.uuid4()), tx_id, rang,
                 p.get("categorie") or "Non classé", p.get("sous_cat") or "",
                 float(p["montant"]), p.get("note") or "",
                 p.get("updated_at") or maintenant))

    def _operation_modifiee(self, tx_id: str) -> None:
        """L'opération passe pour modifiée maintenant. Une opération et ses
        parts voyagent ensemble dans l'export JSON : sans cela, une
        ventilation faite après un export ne gagnerait jamais la fusion."""
        self.conn.execute("UPDATE transactions SET updated_at = ? WHERE id = ?",
                          (_now_iso(), tx_id))

    def _migrate_virement(self):
        """Ajoute la colonne « virement_lie » aux bases d'avant le virement de
        compte à compte. Elle contient l'identifiant de l'autre côté du
        virement, vide pour une opération ordinaire. ALTER TABLE ne touche pas
        aux lignes existantes, et les versions d'avant ignorent la colonne."""
        cols = [r[1] for r in self.conn.execute("PRAGMA table_info(transactions)")]
        if "virement_lie" not in cols:
            self.conn.execute("ALTER TABLE transactions "
                              "ADD COLUMN virement_lie TEXT NOT NULL DEFAULT ''")
            self.conn.commit()

    def _migrate_prevue(self):
        """Ajoute la colonne « prevue » aux bases antérieures à la v1.21.

        ALTER TABLE ... ADD COLUMN ne touche pas aux lignes existantes : elles
        prennent la valeur 0 (opération ordinaire), donc rien ne change pour
        les données déjà enregistrées."""
        cols = [r[1] for r in self.conn.execute("PRAGMA table_info(transactions)")]
        if "prevue" not in cols:
            self.conn.execute("ALTER TABLE transactions "
                              "ADD COLUMN prevue INTEGER NOT NULL DEFAULT 0")
            self.conn.commit()

    def _migrate_sync(self):
        """Ajoute la colonne updated_at aux tables existantes si absente, et
        renseigne les valeurs nulles avec la date de dernière modif de la base."""
        try:
            backfill = datetime.fromtimestamp(
                os.path.getmtime(self.path), tz=timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%SZ")
        except OSError:
            backfill = _now_iso()
        for table in ("transactions", "rules", "recurring"):
            cols = [r[1] for r in self.conn.execute(
                f"PRAGMA table_info({table})")]
            if "updated_at" not in cols:
                self.conn.execute(
                    f"ALTER TABLE {table} ADD COLUMN updated_at TEXT")
            self.conn.execute(
                f"UPDATE {table} SET updated_at = ? WHERE updated_at IS NULL "
                f"OR updated_at = ''", (backfill,))
        # Sens des règles ('' = les deux, 'debit', 'credit') — ajouté en 1.10.0.
        # Reclassement unique des règles existantes : créées depuis des débits,
        # sauf celles qui ciblent Revenus (crédits) ; les virements internes
        # peuvent aller dans les deux sens.
        rcols = [r[1] for r in self.conn.execute("PRAGMA table_info(rules)")]
        if "sens" not in rcols:
            self.conn.execute("ALTER TABLE rules ADD COLUMN sens TEXT DEFAULT ''")
            self.conn.execute("UPDATE rules SET sens='credit' WHERE categorie='Revenus'")
            self.conn.execute(
                "UPDATE rules SET sens='debit' "
                "WHERE categorie NOT IN ('Revenus', 'Virements internes', '')")
        # Horodatages méta (budgets / réglages) : valeur de départ = date de la
        # base, pour une fusion équitable au premier échange (ne pas se laisser
        # écraser par des réglages par défaut d'un autre appareil).
        for mk in ("_meta_settings_updated_at", "_meta_budgets_updated_at"):
            self.conn.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                (mk, backfill))
        self.conn.commit()

    # ── Comptes ─────────────────────────────────────────────────────
    DEFAULT_COMPTE_ID = "compte-1"
    DEFAULT_COMPTE_NOM = "Compte courant"

    def _migrate_comptes(self):
        """Passage au multicomptes (1.24.0), sans rien perdre.

        Les bases d'avant ne connaissaient qu'un seul compte. Toutes leurs
        données sont rattachées ici à un compte « Compte courant », qui
        hérite du solde et de la date de départ enregistrés dans les
        réglages. Pour qui utilisait déjà le logiciel, rien ne change à
        l'écran : il retrouve ses opérations, ses budgets et son solde."""
        # 1. Créer le compte par défaut si la base n'en a aucun.
        if not self.conn.execute("SELECT COUNT(*) FROM comptes").fetchone()[0]:
            brut = self.get_setting("initial_balance", "")
            try:
                solde = float(brut) if brut else None
            except ValueError:
                solde = None
            self.conn.execute(
                "INSERT INTO comptes (id, nom, solde_initial, date_initiale, "
                "ordre, updated_at) VALUES (?, ?, ?, ?, 0, ?)",
                (self.DEFAULT_COMPTE_ID, self.DEFAULT_COMPTE_NOM, solde,
                 # Une base d'avant les comptes multiples apporte sa date ;
                 # une base neuve démarre sur l'année en cours.
                 self.get_setting("initial_date", "") or date_depart_par_defaut(),
                 _now_iso()))

        # Compte auquel rattacher les données déjà présentes : le premier.
        cible = self.conn.execute(
            "SELECT id FROM comptes ORDER BY ordre, nom").fetchone()[0]

        # 2. Colonne compte_id sur les tables qui suivent le compte.
        #    ALTER TABLE ... ADD COLUMN laisse les lignes existantes intactes :
        #    le UPDATE qui suit leur donne le compte par défaut.
        for table in ("transactions", "recurring"):
            cols = [r[1] for r in self.conn.execute(
                f"PRAGMA table_info({table})")]
            if "compte_id" not in cols:
                self.conn.execute(
                    f"ALTER TABLE {table} ADD COLUMN compte_id TEXT")
            self.conn.execute(
                f"UPDATE {table} SET compte_id = ? "
                f"WHERE compte_id IS NULL OR compte_id = ''", (cible,))
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_tx_compte "
                          "ON transactions(compte_id, date)")

        # 3. Budgets : la clé primaire passe de (categorie) à
        #    (compte_id, categorie), pour qu'un même poste puisse avoir un
        #    budget différent sur chaque compte. SQLite ne sait pas modifier
        #    une clé primaire : on recrée la table et on recopie les lignes.
        bcols = [r[1] for r in self.conn.execute("PRAGMA table_info(budgets)")]
        if "compte_id" not in bcols:
            self.conn.execute("""
                CREATE TABLE budgets_nouveau (
                    compte_id TEXT NOT NULL,
                    categorie TEXT NOT NULL,
                    montant   REAL NOT NULL,
                    PRIMARY KEY (compte_id, categorie)
                )""")
            self.conn.execute(
                "INSERT INTO budgets_nouveau (compte_id, categorie, montant) "
                "SELECT ?, categorie, montant FROM budgets", (cible,))
            self.conn.execute("DROP TABLE budgets")
            self.conn.execute("ALTER TABLE budgets_nouveau RENAME TO budgets")
        self.conn.commit()

    def _select_compte_initial(self, compte_id: str = None):
        """Choisit le compte de travail au démarrage : celui demandé, sinon
        le PREMIER de la liste.

        On ne rouvre volontairement PAS sur le dernier compte consulté
        (demande de l'auteur du 17/09/2026) : retrouver l'application sur un compte
        secondaire fait saisir ou importer au mauvais endroit — c'est arrivé le
        16/09/2026 avec un relevé entier importé dans le mauvais compte. Le
        compte du haut de la liste est le compte principal (« Compte courant »
        chez la plupart des utilisateurs), et l'ordre se change dans
        « 🏦 Mes comptes ». Même esprit que l'ouverture sur le mois en cours.

        Le réglage `compte_courant` continue d'être écrit : il sert pendant la
        séance et aux outils qui ouvrent la base sur un compte précis.
        """
        connus = [r["id"] for r in self.list_comptes()]
        if compte_id and compte_id in connus:
            self.compte_id = compte_id
            return
        self.compte_id = connus[0] if connus else None

    def list_comptes(self) -> list[sqlite3.Row]:
        return list(self.conn.execute(
            "SELECT * FROM comptes ORDER BY ordre, nom"))

    def get_compte(self, compte_id: str = None) -> sqlite3.Row:
        return self.conn.execute(
            "SELECT * FROM comptes WHERE id = ?",
            (compte_id or self.compte_id,)).fetchone()

    def nb_operations(self, compte_id: str = None) -> int:
        """Nombre d'opérations enregistrées sur un compte."""
        return self.conn.execute(
            "SELECT COUNT(*) FROM transactions WHERE compte_id = ?",
            (compte_id or self.compte_id,)).fetchone()[0]

    def nom_compte(self, compte_id: str = None) -> str:
        r = self.get_compte(compte_id)
        return r["nom"] if r else ""

    def set_compte_courant(self, compte_id: str):
        """Change le compte de travail, et s'en souvient au prochain lancement."""
        self.compte_id = compte_id
        self.set_setting("compte_courant", compte_id)

    def add_compte(self, nom: str, solde_initial: float = None,
                   date_initiale: str = None) -> str:
        cid = str(uuid.uuid4())
        date_initiale = date_initiale or date_depart_par_defaut()
        ordre = self.conn.execute(
            "SELECT COALESCE(MAX(ordre), -1) + 1 FROM comptes").fetchone()[0]
        self.conn.execute(
            "INSERT INTO comptes (id, nom, solde_initial, date_initiale, "
            "ordre, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (cid, nom, None if solde_initial is None else float(solde_initial),
             date_initiale, ordre, _now_iso()))
        self._commit()
        return cid

    def deplacer_compte(self, compte_id: str, sens: int):
        """Monte (sens = -1) ou descend (sens = +1) un compte dans la liste.

        L'ordre compte vraiment : le compte du haut est celui que Pécule ouvre
        au lancement (voir `_select_compte_initial`). Sans ce réglage, il
        resterait figé à l'ordre de création.

        Aux extrémités, la demande est simplement sans effet. Les numéros
        d'ordre sont renumérotés au passage (0, 1, 2…) : les bases anciennes
        les ont tous à 0, auquel cas seul le nom les départageait.
        """
        ids = [r["id"] for r in self.list_comptes()]
        if compte_id not in ids:
            return
        i = ids.index(compte_id)
        j = i + (1 if sens > 0 else -1)
        if not 0 <= j < len(ids):
            return
        ids[i], ids[j] = ids[j], ids[i]
        with self.batch():
            for rang, cid in enumerate(ids):
                self.update_compte(cid, {"ordre": rang})

    def update_compte(self, compte_id: str, fields: dict):
        fields = {**fields, "updated_at": _now_iso()}
        sets = ", ".join(f"{k} = :{k}" for k in fields)
        fields["id"] = compte_id
        self.conn.execute(f"UPDATE comptes SET {sets} WHERE id = :id", fields)
        self._commit()

    def delete_compte(self, compte_id: str):
        """Supprime un compte ET tout ce qu'il contient (opérations, budgets,
        récurrences). Le dernier compte ne peut pas être supprimé :
        l'application a besoin d'au moins un compte pour fonctionner."""
        if len(self.list_comptes()) <= 1:
            raise ValueError("Impossible de supprimer le dernier compte.")
        with self.batch():
            for table in ("transactions", "recurring"):
                for row in self.conn.execute(
                        f"SELECT id FROM {table} WHERE compte_id = ?",
                        (compte_id,)).fetchall():
                    self._record_deletion(table, row[0])
                self.conn.execute(
                    f"DELETE FROM {table} WHERE compte_id = ?", (compte_id,))
            self.conn.execute(
                "DELETE FROM budgets WHERE compte_id = ?", (compte_id,))
            self.conn.execute("DELETE FROM comptes WHERE id = ?", (compte_id,))
        if self.compte_id == compte_id:
            self._select_compte_initial()

    # Solde et date de départ : propres à chaque compte (ils étaient dans les
    # réglages généraux avant la 1.24.0).
    def solde_initial(self) -> float:
        """Solde de départ du compte de travail (0 s'il n'est pas renseigné)."""
        r = self.get_compte()
        if not r or r["solde_initial"] is None:
            return 0.0
        return float(r["solde_initial"])

    def date_initiale(self) -> str:
        r = self.get_compte()
        return r["date_initiale"] if r else "2025-01-01"

    def set_solde_initial(self, solde: float, date_iso: str):
        self.update_compte(self.compte_id, {"solde_initial": float(solde),
                                            "date_initiale": date_iso})

    def soldes_compte(self, compte_id: str, aujourdhui: str) -> dict:
        """Soldes d'un compte à la date `aujourdhui` (AAAA-MM-JJ), pour le
        récapitulatif de tous les comptes. Les chiffres sont ceux du Bilan
        de ce compte :
          • banque    : solde de départ + opérations POINTÉES dont la date
                        de valeur est passée (le « Solde bancaire réel ») ;
          • attente   : opérations saisies mais pas encore pointées, dont la
                        date est passée ;
          • comptable : banque + attente (le « engagé » du Bilan).
        Les « Transaction exclue » et les opérations datées dans le futur ne
        comptent pas, comme dans le Bilan."""
        # Le compte devient un instant le compte de travail : on obtient
        # ainsi son solde et sa date de départ, et ses opérations, par le
        # même chemin que le Bilan — archives comprises — sans recopier ici
        # ces règles au risque de les voir diverger un jour.
        avant = self.compte_id
        self.compte_id = compte_id
        try:
            try:
                depart = float(self.get_setting("initial_balance", "0"))
            except ValueError:
                depart = 0.0
            date_depart = self.get_setting("initial_date", "2025-01-01")
            operations = self.list_tx()
        finally:
            self.compte_id = avant

        banque = depart
        nb_attente, attente = self.attente_avant_coupure(compte_id)
        derniere_pointee = ""
        for t in operations:
            if t["categorie"] == "Transaction exclue":
                continue
            # Date de valeur : celle où la banque débite vraiment le compte.
            jour = t["date_valeur"] or t["date"]
            if not (date_depart <= jour <= aujourdhui):
                continue
            if t["pointee"]:
                banque += t["montant"]
                derniere_pointee = max(derniere_pointee, jour)
            else:
                attente += t["montant"]
                nb_attente += 1
        return {
            "banque": round(banque, 2),
            "attente": round(attente, 2),
            "nb_attente": nb_attente,
            "comptable": round(banque + attente, 2),
            "derniere_pointee": derniere_pointee,
        }

    # ── Reculer la date de départ ───────────────────────────────────
    # Le piège du nouvel utilisateur (constaté le 12/09/2026) : Pécule demande
    # le solde de départ AVANT le premier import. On y met le solde du jour,
    # daté du jour, puis on importe un an d'historique… qui tombe tout entier
    # avant la date de départ et sort du calcul du solde.
    def proposition_recul_depart(self):
        """Ce qu'il faudrait régler pour que les opérations antérieures à la
        date de départ comptent, SANS changer le solde d'aujourd'hui :
          • date  : celle (date de valeur) de la plus ancienne opération ;
          • solde : l'ancien solde de départ moins les opérations pointées
                    ainsi réintégrées — le solde bancaire reste identique.
        Renvoie None s'il n'y a rien à proposer : aucune opération avant le
        départ, solde de départ jamais saisi (pas de solde du jour à
        préserver), ou archives en place (le départ effectif en dépend)."""
        r = self.get_compte()
        if not r or r["solde_initial"] is None or (r["archive_jusqua"] or ""):
            return None
        depart = r["date_initiale"] or ""
        # Même filtre que le bandeau du Bilan : date de valeur, hors
        # « Transaction exclue ».
        avant = [t for t in self.list_tx()
                 if t["categorie"] != "Transaction exclue"
                 and (t["date_valeur"] or t["date"]) < depart]
        if not avant:
            return None
        ancien = float(r["solde_initial"])
        # Seules les opérations pointées entrent dans le solde bancaire : ce
        # sont elles qu'il faut retrancher du solde de départ.
        pointees = sum(t["montant"] for t in avant if t["pointee"])
        return {
            "nb": len(avant),
            "nb_non_pointees": sum(1 for t in avant if not t["pointee"]),
            "date": min((t["date_valeur"] or t["date"]) for t in avant),
            "solde": round(ancien - pointees, 2),
            "ancienne_date": depart,
            "ancien_solde": ancien,
        }

    def reculer_depart(self, proposition: dict):
        """Applique une proposition de proposition_recul_depart()."""
        self.set_solde_initial(proposition["solde"], proposition["date"])

    # ── Premier relevé ──────────────────────────────────────────────
    # Au premier lancement, on importe d'abord, et l'on donne le solde
    # ensuite : Pécule en déduit la date et le solde de départ.
    def bornes_operations(self):
        """(première date, dernière date, nombre) des opérations du compte de
        travail, hors « Transaction exclue ». Ce sont les dates d'opération,
        celles qu'on lit sur le relevé. None si le compte est vide."""
        txs = [t for t in self.list_tx()
               if t["categorie"] != "Transaction exclue"]
        if not txs:
            return None
        dates = [t["date"] for t in txs]
        return (min(dates), max(dates), len(txs))

    def depart_depuis_solde(self, solde: float, date_solde: str):
        """Règle la date et le solde de départ d'après le solde du compte au
        jour `date_solde` (la dernière opération du relevé) :
          • date  : la plus ancienne opération (date de valeur, celle du
                    calcul du solde) ;
          • solde : `solde` moins les opérations pointées déjà passées en
                    banque ce jour-là. Le Bilan affiche alors `solde` à cette
                    date ; un achat carte débité plus tard (débit différé)
                    viendra s'en retrancher le jour de son débit.
        Renvoie (date de départ, solde de départ)."""
        txs = [t for t in self.list_tx()
               if t["categorie"] != "Transaction exclue"]
        depart = min((t["date_valeur"] or t["date"]) for t in txs)
        passees = sum(t["montant"] for t in txs
                      if t["pointee"]
                      and (t["date_valeur"] or t["date"]) <= date_solde)
        initial = round(solde - passees, 2)
        self.set_solde_initial(initial, depart)
        return depart, initial

    # ── Archives ────────────────────────────────────────────────────
    # Archiver, c'est mettre de côté les opérations anciennes sans rien
    # perdre : elles restent dans la base, simplement écartées des listes,
    # des graphiques et des périodes proposées. Une case « Voir les archives »
    # les remontre, et le désarchivage rétablit tout.
    #
    # Le solde reste juste parce que les opérations archivées ne disparaissent
    # pas du calcul : leur total vient s'ajouter au solde de départ, qui se
    # décale à la date de coupure. C'est exactement ce que fait une banque en
    # ouvrant un nouveau relevé sur un solde reporté.

    def _migrate_archives(self):
        """Ajoute de quoi archiver (1.25.0). Rien n'est archivé au départ."""
        cols = [r[1] for r in self.conn.execute(
            "PRAGMA table_info(transactions)")]
        if "archivee" not in cols:
            self.conn.execute("ALTER TABLE transactions "
                              "ADD COLUMN archivee INTEGER NOT NULL DEFAULT 0")
        ccols = [r[1] for r in self.conn.execute("PRAGMA table_info(comptes)")]
        if "archive_jusqua" not in ccols:
            self.conn.execute("ALTER TABLE comptes ADD COLUMN archive_jusqua TEXT")
        self.conn.commit()

    def _migrate_sautees(self):
        """Ajoute la colonne des échéances sautées (1.41.26). Les récurrences
        existantes la reçoivent vide : rien n'est sauté, rien ne change."""
        cols = [r[1] for r in self.conn.execute("PRAGMA table_info(recurring)")]
        if "sautees" not in cols:
            self.conn.execute("ALTER TABLE recurring "
                              "ADD COLUMN sautees TEXT NOT NULL DEFAULT ''")
        self.conn.commit()

    def archive_jusqua(self, compte_id: str = None) -> str:
        """Date de coupure du compte ('' si rien n'est archivé)."""
        r = self.get_compte(compte_id)
        return (r["archive_jusqua"] or "") if r else ""

    def nb_archivees(self, compte_id: str = None) -> int:
        return self.conn.execute(
            "SELECT COUNT(*) FROM transactions "
            "WHERE compte_id = ? AND archivee = 1",
            (compte_id or self.compte_id,)).fetchone()[0]

    def total_archivees(self, compte_id: str = None) -> float:
        """Ce que le solde de départ reporte quand les archives sont masquées :
        les opérations archivées qui comptent dans le solde, et celles
        saisies ou importées APRÈS l'archivage à une date antérieure à la
        coupure. Ces dernières restent visibles, mais précèdent le départ
        reporté : le solde les ignorait (audit du 27/12/2026, E1).
        Le filtre est celui du Bilan : pointées, hors « Transaction exclue »,
        et datées (date de valeur) à partir de la date de départ du compte.
        Sans cette dernière condition, archiver une opération antérieure au
        départ la faisait entrer dans le solde (corrigé le 11/09/2026)."""
        cid = compte_id or self.compte_id
        r = self.conn.execute(
            "SELECT COALESCE(SUM(montant), 0) FROM transactions "
            "WHERE compte_id = ? AND pointee = 1 "
            "AND (archivee = 1 "
            "     OR COALESCE(NULLIF(date_valeur, ''), date) <= ?) "
            "AND categorie <> 'Transaction exclue' "
            "AND COALESCE(NULLIF(date_valeur, ''), date) >= "
            "    (SELECT date_initiale FROM comptes WHERE id = ?)",
            (cid, self.archive_jusqua(cid), cid)).fetchone()
        return round(float(r[0]), 2)

    def attente_avant_coupure(self, compte_id: str = None) -> tuple[int, float]:
        """(nombre, total) des opérations NON pointées, visibles, datées
        d'avant la coupure d'un archivage : saisies après lui, elles restent
        « en attente » comme les autres (audit du 27/12/2026, E1). (0, 0.0)
        sans archives, ou quand on les montre : elles suivent alors le
        calcul ordinaire."""
        cid = compte_id or self.compte_id
        coupure = self.archive_jusqua(cid)
        if not coupure or self.voir_archives:
            return 0, 0.0
        n, total = self.conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(montant), 0) FROM transactions "
            "WHERE compte_id = ? AND archivee = 0 AND pointee = 0 "
            "AND categorie <> 'Transaction exclue' "
            "AND COALESCE(NULLIF(date_valeur, ''), date) <= ? "
            "AND COALESCE(NULLIF(date_valeur, ''), date) >= "
            "    (SELECT date_initiale FROM comptes WHERE id = ?)",
            (cid, coupure, cid)).fetchone()
        return n, round(float(total), 2)

    def a_archiver(self, jusqua: str, compte_id: str = None) -> int:
        """Combien d'opérations seraient archivées par une coupure à cette
        date (incluse). On se fie à la date de valeur, celle du relevé."""
        return self.conn.execute(
            "SELECT COUNT(*) FROM transactions WHERE compte_id = ? "
            "AND archivee = 0 AND COALESCE(NULLIF(date_valeur, ''), date) <= ?",
            (compte_id or self.compte_id, jusqua)).fetchone()[0]

    def non_pointees_a_archiver(self, jusqua: str,
                                compte_id: str = None) -> tuple[int, float]:
        """(nombre, total) des opérations NON pointées qu'une coupure à
        cette date archiverait. Elles comptent dans le solde comptable tant
        qu'elles sont visibles, mais total_archivees() ne reporte que les
        pointées : archivées, elles en sortent, et il faut le dire avant
        (audit du 30/10/2026). « Transaction exclue » ne compte jamais."""
        n, total = self.conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(montant), 0) FROM transactions "
            "WHERE compte_id = ? AND archivee = 0 AND pointee = 0 "
            "AND categorie <> 'Transaction exclue' "
            "AND COALESCE(NULLIF(date_valeur, ''), date) <= ?",
            (compte_id or self.compte_id, jusqua)).fetchone()
        return n, round(float(total), 2)

    def archiver(self, jusqua: str, compte_id: str = None) -> int:
        """Archive les opérations jusqu'à cette date incluse. Renvoie le
        nombre d'opérations concernées."""
        cid = compte_id or self.compte_id
        n = self.a_archiver(jusqua, cid)
        if not n:
            return 0
        self.conn.execute(
            "UPDATE transactions SET archivee = 1 WHERE compte_id = ? "
            "AND archivee = 0 AND COALESCE(NULLIF(date_valeur, ''), date) <= ?",
            (cid, jusqua))
        self.conn.execute(
            "UPDATE comptes SET archive_jusqua = ?, updated_at = ? WHERE id = ?",
            (jusqua, _now_iso(), cid))
        self._commit()
        return n

    def desarchiver(self, compte_id: str = None) -> int:
        """Remet toutes les archives du compte à la vue. Rien n'est recréé :
        les opérations n'avaient jamais quitté la base."""
        cid = compte_id or self.compte_id
        n = self.nb_archivees(cid)
        self.conn.execute(
            "UPDATE transactions SET archivee = 0 WHERE compte_id = ?", (cid,))
        self.conn.execute(
            "UPDATE comptes SET archive_jusqua = NULL, updated_at = ? "
            "WHERE id = ?", (_now_iso(), cid))
        self._commit()
        return n

    def set_voir_archives(self, voir: bool):
        """Affiche ou masque les opérations archivées. Le solde de départ
        suit : il repart du tout début quand on montre les archives."""
        self.voir_archives = bool(voir)

    # ── Transactions ────────────────────────────────────────────────
    def list_tx_avec_archives(self) -> list[sqlite3.Row]:
        """Toutes les opérations du compte de travail, archivées comprises,
        qu'on les affiche ou non. Pour l'import : une opération archivée est
        toujours dans la base, la recréer échouait (audit du 14/10/2026, A03)."""
        return list(self.conn.execute(
            "SELECT * FROM transactions WHERE compte_id = ? "
            "ORDER BY date DESC", (self.compte_id,)))

    def list_tx(self) -> list[sqlite3.Row]:
        """Opérations du compte de travail, de la plus récente à la plus
        ancienne. Les archivées sont écartées, sauf si l'on a demandé à les
        voir : tout le reste de l'application s'appuie sur cette méthode, elle
        seule décide donc de ce qui est affiché."""
        if self.voir_archives:
            return list(self.conn.execute(
                "SELECT * FROM transactions WHERE compte_id = ? "
                "ORDER BY date DESC", (self.compte_id,)))
        return list(self.conn.execute(
            "SELECT * FROM transactions WHERE compte_id = ? AND archivee = 0 "
            "ORDER BY date DESC", (self.compte_id,)))

    def insert_tx(self, tx: dict):
        # « prevue » est facultative pour l'appelant : une opération ordinaire
        # n'a pas à s'en préoccuper.
        tx = {**tx, "updated_at": tx.get("updated_at") or _now_iso(),
              "prevue": 1 if tx.get("prevue") else 0,
              "virement_lie": tx.get("virement_lie") or "",
              "compte_id": tx.get("compte_id") or self.compte_id}
        self.conn.execute("""
            INSERT INTO transactions (id, compte_id, date, date_valeur, libelle,
                libelle_op, reference, type, categorie, sous_cat, info, montant,
                pointee, prevue, virement_lie, updated_at)
            VALUES (:id, :compte_id, :date, :date_valeur, :libelle,
                :libelle_op, :reference, :type, :categorie, :sous_cat, :info,
                :montant, :pointee, :prevue, :virement_lie, :updated_at)
        """, tx)
        self._clear_deletion("transactions", tx["id"])
        self._commit()

    def update_tx(self, tx_id: str, fields: dict):
        fields = {**fields, "updated_at": fields.get("updated_at") or _now_iso()}
        sets = ", ".join(f"{k} = :{k}" for k in fields)
        fields["id"] = tx_id
        self.conn.execute(f"UPDATE transactions SET {sets} WHERE id = :id", fields)
        # Montant changé (fenêtre, virement lié, import) : les parts d'une
        # opération ventilée suivent, sinon leur somme ne ferait plus le total.
        if "montant" in fields:
            self._ajuster_parts(tx_id, fields["montant"])
        self._commit()

    def _ajuster_parts(self, tx_id: str, montant: float) -> None:
        """Remet la somme des parts au nouveau montant de l'opération.

        - La première part prend la différence, comme dans la fenêtre
          « Ventiler », où elle est toujours le reste.
        - Si elle changeait alors de signe ou tombait à zéro, toutes les
          parts sont ramenées en proportion (le reste des arrondis va à la
          plus grosse).
        - Montant nul ou de l'autre signe : une ventilation n'a plus de sens,
          elle est retirée (l'opération garde sa propre catégorie)."""
        parts = self.parts_de(tx_id)
        if not parts:
            return
        cible = round((montant or 0) * 100)            # en centimes
        cents = [round(p["montant"] * 100) for p in parts]
        somme = sum(cents)
        if cible == somme:
            return
        if cible == 0 or (cible > 0) != (somme > 0):
            self.conn.execute("DELETE FROM parts_operation WHERE tx_id = ?",
                              (tx_id,))
            return
        premiere = cents[0] + (cible - somme)
        if premiere != 0 and (premiere > 0) == (cible > 0):
            nouveaux = [premiere] + cents[1:]
        else:
            nouveaux = [round(c * cible / somme) for c in cents]
            grosse = max(range(len(nouveaux)), key=lambda i: abs(nouveaux[i]))
            nouveaux[grosse] += cible - sum(nouveaux)
            if any(c == 0 for c in nouveaux):
                # Une part réduite à rien : plus de ventilation possible.
                self.conn.execute("DELETE FROM parts_operation WHERE tx_id = ?",
                                  (tx_id,))
                return
        maintenant = _now_iso()
        for p, c in zip(parts, nouveaux):
            if c != round(p["montant"] * 100):
                self.conn.execute(
                    "UPDATE parts_operation SET montant = ?, updated_at = ? "
                    "WHERE id = ?", (c / 100, maintenant, p["id"]))

    def delete_tx(self, tx_id: str):
        self._record_deletion("transactions", tx_id)
        self.conn.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
        # Les parts partent avec leur opération (pas de cascade automatique,
        # voir _migrate_parts).
        self.conn.execute("DELETE FROM parts_operation WHERE tx_id = ?", (tx_id,))
        self._commit()

    # ── Pièces jointes (factures) ───────────────────────────────────
    def dossier_pieces(self) -> Path:
        """Dossier des copies de factures, à côté du fichier de base."""
        return Path(self.path).resolve().parent / "pieces"

    def pieces_de(self, tx_id: str) -> list[sqlite3.Row]:
        """Pièces jointes d'une opération, de la plus ancienne à la plus récente."""
        return list(self.conn.execute(
            "SELECT * FROM pieces_jointes WHERE tx_id = ? "
            "ORDER BY ajoute_le, id", (tx_id,)))

    def tx_ids_avec_pieces(self) -> set[str]:
        """Identifiants des opérations qui ont au moins une pièce jointe."""
        return {r[0] for r in self.conn.execute(
            "SELECT DISTINCT tx_id FROM pieces_jointes")}

    def empreintes_jointes(self) -> dict[str, set[str]]:
        """{empreinte d'un fichier : opérations où il est joint}. Sert à
        reconnaître une facture déjà jointe, même renommée ou déplacée."""
        res: dict[str, set[str]] = {}
        for r in self.conn.execute(
                "SELECT empreinte, tx_id FROM pieces_jointes "
                "WHERE empreinte != ''"):
            res.setdefault(r["empreinte"], set()).add(r["tx_id"])
        return res

    def chemin_piece(self, piece) -> Path:
        """Chemin de la copie d'une pièce. Refuse tout nom qui sortirait du
        dossier « pieces » (une base trafiquée ne doit pas faire ouvrir ou
        effacer un autre fichier). Le fichier peut manquer : à l'appelant de
        le tester."""
        dossier = self.dossier_pieces().resolve()
        chemin = (dossier / str(piece["fichier"])).resolve()
        if chemin.parent != dossier:
            raise ValueError("Nom de pièce jointe invalide.")
        return chemin

    def ajouter_piece(self, tx_id: str, source) -> str:
        """Joint une facture à une opération : copie le fichier dans « pieces »
        et enregistre le lien. Rend l'identifiant de la pièce.

        L'original n'est jamais déplacé ni modifié. Le même fichier (même
        contenu) joint deux fois à la même opération n'est gardé qu'une fois.
        Lève FileNotFoundError (fichier absent) ou ValueError (format refusé)."""
        source = Path(source)
        if not source.is_file():
            raise FileNotFoundError(str(source))
        if not pieces.extension_acceptee(source):
            raise ValueError(
                "Format non accepté : joignez un PDF ou une image "
                "(png, jpg).")
        empreinte = pieces.empreinte(source)
        for p in self.pieces_de(tx_id):
            if p["empreinte"] == empreinte:
                return p["id"]
        piece_id = str(uuid.uuid4())
        nom = pieces.nom_sur(source.name)
        fichier = f"{piece_id[:8]}_{nom}"
        dossier = self.dossier_pieces()
        dossier.mkdir(parents=True, exist_ok=True)
        copie = dossier / fichier
        shutil.copy2(source, copie)
        try:
            self.conn.execute(
                "INSERT INTO pieces_jointes (id, tx_id, nom, fichier, "
                "empreinte, ajoute_le, updated_at) VALUES (?,?,?,?,?,?,?)",
                (piece_id, tx_id, nom, fichier, empreinte, _now_iso(),
                 _now_iso()))
            self._commit()
        except BaseException:
            copie.unlink(missing_ok=True)       # pas de copie sans lien
            raise
        return piece_id

    def retirer_piece(self, piece_id: str):
        """Détache une facture de son opération : la ligne est effacée, et SA
        COPIE part dans la réserve (« pieces/retirees »), où elle attend
        environ 13 mois avant d'être effacée. Le fichier d'origine, lui,
        n'est jamais touché.

        Pourquoi une réserve : la sauvegarde automatique du jour ne copie que
        la base. Si la copie était effacée tout de suite, une sauvegarde
        remise en place citerait une facture qui n'existe plus."""
        row = self.conn.execute(
            "SELECT * FROM pieces_jointes WHERE id = ?", (piece_id,)).fetchone()
        if row is None:
            return
        self.conn.execute("DELETE FROM pieces_jointes WHERE id = ?", (piece_id,))
        self._commit()
        try:
            copie = self.chemin_piece(row)
            if copie.is_file():
                reserve = self.dossier_reserve_pieces()
                reserve.mkdir(parents=True, exist_ok=True)
                rangee = reserve / copie.name
                os.replace(copie, rangee)
                # La date du fichier devient celle du retrait : c'est d'elle
                # que partent les 13 mois (voir vider_reserve_ancienne).
                os.utime(rangee, None)
        except (ValueError, OSError):
            pass

    def dossier_reserve_pieces(self) -> Path:
        """Réserve des copies de factures retirées, dans le dossier « pieces »."""
        return self.dossier_pieces() / "retirees"

    def remettre_pieces_de_la_reserve(self) -> int:
        """Remet en place les copies qu'une base cite mais qui sont dans la
        réserve : c'est le cas après avoir recopié une sauvegarde plus
        ancienne à la place de la base. Rend leur nombre. Lancé à
        l'ouverture, avant la purge des factures orphelines."""
        reserve = self.dossier_reserve_pieces()
        if not reserve.is_dir():
            return 0
        n = 0
        for row in self.conn.execute("SELECT * FROM pieces_jointes"):
            try:
                chemin = self.chemin_piece(row)
            except ValueError:
                continue                 # nom refusé : on n'y touche pas
            rangee = reserve / chemin.name
            if not chemin.exists() and rangee.is_file():
                try:
                    os.replace(rangee, chemin)
                    n += 1
                except OSError:
                    pass
        return n

    def vider_reserve_ancienne(self, jours: int = JOURS_RESERVE_PIECES) -> int:
        """Efface les copies retirées depuis plus de `jours` jours (la date du
        fichier est celle du retrait). Rend leur nombre. Lancé à l'ouverture,
        après la remise en place : une copie encore citée par la base a déjà
        quitté la réserve."""
        reserve = self.dossier_reserve_pieces()
        if not reserve.is_dir():
            return 0
        limite = datetime.now().timestamp() - jours * 86400
        n = 0
        for f in reserve.iterdir():
            try:
                if f.is_file() and f.stat().st_mtime < limite:
                    f.unlink()
                    n += 1
            except OSError:
                pass
        return n

    def recevoir_piece(self, rec: dict, contenu: bytes) -> Optional[Path]:
        """Ajoute une facture venue d'un export (fusion). Rend le chemin de la
        copie écrite, ou None si elle n'est pas à ajouter : déjà connue (même
        identifiant), opération absente d'ici, ou même contenu déjà joint à
        cette opération. Ne retire ni ne remplace jamais une facture du poste.

        `rec` et `contenu` ont été vérifiés par sync.verifier_export (nom
        accepté, empreinte qui correspond au contenu). Le nom du fichier
        local est refait ici : celui de l'autre poste ne voyage pas."""
        if self.conn.execute("SELECT 1 FROM pieces_jointes WHERE id = ?",
                             (rec["id"],)).fetchone():
            return None
        if not self.conn.execute("SELECT 1 FROM transactions WHERE id = ?",
                                 (rec["tx_id"],)).fetchone():
            return None
        if any(p["empreinte"] == rec["empreinte"]
               for p in self.pieces_de(rec["tx_id"])):
            return None
        nom = pieces.nom_sur(rec["nom"])
        fichier = f"{rec['id'][:8]}_{nom}"
        dossier = self.dossier_pieces()
        dossier.mkdir(parents=True, exist_ok=True)
        copie = self.chemin_piece({"fichier": fichier})   # reste dans « pieces »
        temporaire = copie.with_name(copie.name + ".tmp")
        temporaire.write_bytes(contenu)
        os.replace(temporaire, copie)
        try:
            self.conn.execute(
                "INSERT INTO pieces_jointes (id, tx_id, nom, fichier, "
                "empreinte, ajoute_le, updated_at) VALUES (?,?,?,?,?,?,?)",
                (rec["id"], rec["tx_id"], nom, fichier, rec["empreinte"],
                 rec.get("ajoute_le") or _now_iso(),
                 rec.get("updated_at") or _now_iso()))
            self._commit()
        except BaseException:
            copie.unlink(missing_ok=True)       # pas de copie sans lien
            raise
        return copie

    def purger_pieces_orphelines(self) -> int:
        """Retire les pièces dont l'opération n'existe plus (leurs copies
        partent dans la réserve, voir retirer_piece). Rend leur nombre.

        Supprimer une opération ne touche pas à ses pièces, pour que « Annuler »
        puisse tout rendre ; ce nettoyage est lancé plus tard, à l'ouverture."""
        orphelines = list(self.conn.execute(
            "SELECT p.id FROM pieces_jointes p "
            "LEFT JOIN transactions t ON t.id = p.tx_id WHERE t.id IS NULL"))
        for r in orphelines:
            self.retirer_piece(r["id"])
        return len(orphelines)

    # ── Virement de compte à compte ─────────────────────────────────
    def creer_virement(self, de: str, vers: str, date_iso: str, montant: float,
                       note: str = "") -> tuple[str, str]:
        """Crée d'un coup la sortie sur `de` et l'entrée sur `vers`, liées.

        Les deux sont « prévues » : à l'import, la ligne du relevé vient les
        compléter au lieu de faire doublon, comme pour une échéance saisie
        d'avance (csv_import.trouver_echeance_prevue). Rend (sortie, entrée)."""
        if de == vers:
            raise ValueError("Choisissez deux comptes différents.")
        sortie, entree = str(uuid.uuid4()), str(uuid.uuid4())
        commun = {"date": date_iso, "date_valeur": date_iso, "reference": "",
                  "categorie": "Virements internes", "sous_cat": "",
                  "info": note, "pointee": 0, "prevue": 1}
        vers_nom = f"Virement vers {self.nom_compte(vers)}"
        depuis_nom = f"Virement depuis {self.nom_compte(de)}"
        with self.batch():
            self.insert_tx({**commun, "id": sortie, "compte_id": de,
                            "libelle": vers_nom, "libelle_op": vers_nom,
                            "type": "Virement", "montant": -abs(montant),
                            "virement_lie": entree})
            self.insert_tx({**commun, "id": entree, "compte_id": vers,
                            "libelle": depuis_nom, "libelle_op": depuis_nom,
                            "type": "Virement recu", "montant": abs(montant),
                            "virement_lie": sortie})
        return sortie, entree

    def operation_liee(self, tx_id: str) -> Optional[dict]:
        """L'autre côté du virement, ou None : opération ordinaire, ou autre
        côté disparu (compte supprimé, doublon retiré)."""
        r = self.conn.execute(
            "SELECT l.* FROM transactions t "
            "JOIN transactions l ON l.id = t.virement_lie "
            "WHERE t.id = ?", (tx_id,)).fetchone()
        return dict(r) if r else None

    def modifier_avec_liee(self, tx_id: str, fields: dict) -> str:
        """Modifie une opération saisie à la main, et l'autre côté du virement
        si la date ou le montant changent.

        Passe par ici ce que l'utilisateur corrige lui-même, et non l'import :
        chaque compte a son relevé, la banque peut dater les deux côtés
        différemment. Un côté déjà pointé correspond au relevé : il n'est pas
        changé. Rend "repercutee", "protegee" ou "" si l'autre côté n'est pas
        concerné."""
        avant = self.conn.execute("SELECT date, date_valeur, montant "
                                  "FROM transactions WHERE id = ?",
                                  (tx_id,)).fetchone()
        liee = self.operation_liee(tx_id)
        with self.batch():
            self.update_tx(tx_id, fields)
            change = avant is not None and any(
                c in fields and fields[c] != avant[c]
                for c in ("date", "date_valeur", "montant"))
            if liee is None or not change:
                return ""
            if liee["pointee"]:
                return "protegee"
            suite = {c: fields[c] for c in ("date", "date_valeur") if c in fields}
            if "montant" in fields:
                suite["montant"] = -fields["montant"]
            self.update_tx(liee["id"], suite)
        return "repercutee"

    def restaurer_tx(self, lignes: list[dict]):
        """Remet des opérations supprimées, telles qu'elles étaient (bouton
        « Annuler » de la liste des Opérations).

        Chaque ligne est une opération relue AVANT sa suppression (toutes ses
        colonnes). La trace laissée par delete_tx est effacée, sinon la
        fusion d'un export JSON supprimerait de nouveau l'opération ; et la
        date de mise à jour passe à maintenant, pour qu'une fusion la tienne
        pour la version la plus récente."""
        colonnes = {r[1] for r in self.conn.execute(
            "PRAGMA table_info(transactions)")}
        for t in lignes:
            valeurs = {k: v for k, v in t.items() if k in colonnes}
            valeurs["updated_at"] = _now_iso()
            noms = ", ".join(valeurs)
            marques = ", ".join(f":{k}" for k in valeurs)
            self.conn.execute(
                f"INSERT OR REPLACE INTO transactions ({noms}) VALUES ({marques})",
                valeurs)
            self._clear_deletion("transactions", t["id"])
            # Opération ventilée : ses parts, relues avant la suppression
            # (clé « _parts »), reviennent telles quelles, mêmes identifiants.
            if t.get("_parts"):
                self._ecrire_parts(t["id"], t["_parts"])
        self._commit()

    def toggle_pointee(self, tx_id: str):
        """Bascule le pointage — et CONFIRME l'opération si elle était prévue.

        Pointer, c'est dire « la banque l'a passée » : une échéance saisie
        d'avance cesse alors d'être une prévision. Sans cela elle gardait les
        deux étiquettes à la fois, ce qui la faisait écarter des échéances à
        rattacher au prochain import (`csv_import.py`) et affaiblissait la
        détection des doublons.

        Le retour en arrière ne rend pas son statut de prévision à l'opération :
        en la dépointant, rien ne permet de deviner qu'elle avait été saisie
        d'avance. Dans le CASE, `pointee` vaut encore sa valeur AVANT la
        bascule : elle est à 0 quand on est en train de pointer."""
        self.conn.execute(
            "UPDATE transactions SET pointee = 1 - pointee, "
            "prevue = CASE WHEN pointee = 0 THEN 0 ELSE prevue END, "
            "updated_at = ? WHERE id = ?", (_now_iso(), tx_id))
        self._commit()

    def all_categories_used(self) -> list[str]:
        filtre = "" if self.voir_archives else " AND archivee = 0"
        rows = self.conn.execute(
            f"SELECT DISTINCT categorie FROM transactions WHERE compte_id = ?"
            f"{filtre} ORDER BY categorie", (self.compte_id,))
        return [r[0] for r in rows if r[0]]

    # ── Catégories proposées ────────────────────────────────────────
    # Les 17 catégories livrées d'origine sont toujours proposées, même
    # inutilisées. Qui n'a ni animaux, ni enfants, ni épargne traîne des
    # entrées qui ne lui serviront jamais : il peut les masquer. Masquer
    # n'efface RIEN — ni catégorie, ni opération — c'est un simple filtre
    # d'affichage, réversible à tout instant.
    #
    # Le réglage est global et non par compte : les catégories le sont aussi.
    def categories_masquees(self) -> list[str]:
        brut = self.get_setting("categories_masquees", "")
        return [c for c in (x.strip() for x in brut.split("\n")) if c]

    def set_categories_masquees(self, noms: list[str]):
        self.set_setting("categories_masquees",
                         "\n".join(dict.fromkeys(n.strip() for n in noms if n.strip())))

    def categories_utilisees_partout(self) -> set[str]:
        """Catégories portées par au moins une opération, TOUS comptes et
        archives confondus. Sert de garde-fou au masquage."""
        rows = self.conn.execute(
            "SELECT DISTINCT categorie FROM transactions WHERE categorie <> ''")
        return {r[0] for r in rows if r[0]}

    def nb_operations_categorie(self, categorie: str) -> int:
        """Combien d'opérations portent cette catégorie, tous comptes et
        archives confondus. Sert à expliquer pourquoi elle n'est pas masquable."""
        return self.conn.execute(
            "SELECT COUNT(*) FROM transactions WHERE categorie = ?",
            (categorie,)).fetchone()[0]

    def categories_proposees(self) -> list[str]:
        """La liste offerte dans les menus déroulants.

        Deux garde-fous, appliqués ici plutôt qu'au moment de masquer, pour
        que la liste se répare toute seule :

        * une catégorie **utilisée** reste proposée même si elle figure parmi
          les masquées — sans quoi l'opération qui la porte ne pourrait plus
          être reclassée sous son propre libellé, et un import pourrait
          ressusciter une catégorie devenue invisible ;
        * `CATEGORIES_NON_MASQUABLES` reste toujours là.
        """
        toutes = set(self.all_categories_used()) | set(CATEGORIES_DEFAUT)
        masquees = (set(self.categories_masquees())
                    - self.categories_utilisees_partout()
                    - set(CATEGORIES_NON_MASQUABLES))
        return sorted(toutes - masquees)

    # ── Règles ──────────────────────────────────────────────────────
    def list_rules(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM rules"))

    def insert_rule(self, rule: dict):
        rule = {**rule, "updated_at": rule.get("updated_at") or _now_iso(),
                "sens": rule.get("sens") or ""}
        self.conn.execute("""
            INSERT INTO rules (id, pattern, amount, categorie, sous_cat,
                no_overwrite, created_at, updated_at, sens)
            VALUES (:id, :pattern, :amount, :categorie, :sous_cat,
                :no_overwrite, :created_at, :updated_at, :sens)
        """, rule)
        self._clear_deletion("rules", rule["id"])
        self._commit()

    def update_rule(self, rule_id: str, fields: dict):
        fields = {**fields, "updated_at": fields.get("updated_at") or _now_iso()}
        sets = ", ".join(f"{k} = :{k}" for k in fields)
        fields["id"] = rule_id
        self.conn.execute(f"UPDATE rules SET {sets} WHERE id = :id", fields)
        self._commit()

    def delete_rule(self, rule_id: str):
        self._record_deletion("rules", rule_id)
        self.conn.execute("DELETE FROM rules WHERE id = ?", (rule_id,))
        self._commit()

    # ── Budgets ─────────────────────────────────────────────────────
    def list_budgets(self) -> dict[str, float]:
        """Budgets du compte de travail (chaque compte a les siens)."""
        return {r[0]: r[1] for r in self.conn.execute(
            "SELECT categorie, montant FROM budgets WHERE compte_id = ?",
            (self.compte_id,))}

    def set_budget(self, categorie: str, montant: float):
        self.conn.execute("""
            INSERT INTO budgets (compte_id, categorie, montant) VALUES (?, ?, ?)
            ON CONFLICT(compte_id, categorie)
                DO UPDATE SET montant = excluded.montant
        """, (self.compte_id, categorie, montant))
        self._commit()
        self.set_setting("_meta_budgets_updated_at", _now_iso())

    # ── Récurrent ───────────────────────────────────────────────────
    def list_recurring(self) -> list[sqlite3.Row]:
        """Récurrences du compte de travail."""
        return list(self.conn.execute(
            "SELECT * FROM recurring WHERE compte_id = ? ORDER BY libelle",
            (self.compte_id,)))

    def insert_recurring(self, rec: dict):
        rec = {**rec, "updated_at": rec.get("updated_at") or _now_iso(),
               "compte_id": rec.get("compte_id") or self.compte_id}
        self.conn.execute("""
            INSERT INTO recurring (id, compte_id, libelle, montant, categorie,
                sous_cat, type, frequency, day_of_month, start_date, end_date,
                actif, updated_at)
            VALUES (:id, :compte_id, :libelle, :montant, :categorie,
                :sous_cat, :type, :frequency, :day_of_month, :start_date,
                :end_date, :actif, :updated_at)
        """, rec)
        self._clear_deletion("recurring", rec["id"])
        self._commit()

    def update_recurring(self, rec_id: str, fields: dict):
        fields = {**fields, "updated_at": fields.get("updated_at") or _now_iso()}
        sets = ", ".join(f"{k} = :{k}" for k in fields)
        fields["id"] = rec_id
        self.conn.execute(f"UPDATE recurring SET {sets} WHERE id = :id", fields)
        self._commit()

    def _poser_sautees(self, rec_id: str, dates: set):
        """Réécrit la liste des dates sautées, triée. La date de mise à jour
        avance : une fusion JSON transporte ce choix comme le reste."""
        self.conn.execute(
            "UPDATE recurring SET sautees = ?, updated_at = ? WHERE id = ?",
            (",".join(sorted(dates)), _now_iso(), rec_id))
        self._commit()

    def _sautees_de(self, rec_id: str) -> set:
        row = self.conn.execute(
            "SELECT sautees FROM recurring WHERE id = ?", (rec_id,)).fetchone()
        return dates_sautees({"sautees": row[0]}) if row else set()

    def sauter_echeance(self, rec_id: str, date_iso: str):
        """« Pas ce mois-ci » : cette échéance ne sera plus attendue."""
        self._poser_sautees(rec_id, self._sautees_de(rec_id) | {date_iso})

    def retablir_echeance(self, rec_id: str, date_iso: str):
        """Annule un saut : l'échéance est de nouveau attendue."""
        self._poser_sautees(rec_id, self._sautees_de(rec_id) - {date_iso})

    def delete_recurring(self, rec_id: str):
        self._record_deletion("recurring", rec_id)
        self.conn.execute("DELETE FROM recurring WHERE id = ?", (rec_id,))
        self._commit()

    # ── Settings ────────────────────────────────────────────────────
    # Le solde et la date de départ appartiennent au COMPTE depuis la 1.24.0.
    # Ils restent lisibles et modifiables sous leurs anciens noms de réglage :
    # tout le code qui s'en sert continue de fonctionner sans changement, et
    # s'applique automatiquement au compte de travail.
    COMPTE_SETTINGS = {"initial_balance": "solde_initial",
                       "initial_date": "date_initiale"}

    def get_setting(self, key: str, default: str = "") -> str:
        if key in self.COMPTE_SETTINGS and self.compte_id:
            r = self.get_compte()
            # Quand des opérations sont archivées et masquées, le compte
            # « commence » à la coupure : le solde de départ englobe alors
            # tout ce qui a été archivé, et la date de départ est le
            # lendemain de la coupure. Sans cela, masquer des opérations
            # fausserait le solde de la même façon qu'en supprimer.
            coupure = (r["archive_jusqua"] or "") if r else ""
            if coupure and not self.voir_archives:
                if key == "initial_balance":
                    base = 0.0 if not r or r["solde_initial"] is None \
                        else float(r["solde_initial"])
                    total = round(base + self.total_archivees(), 2)
                    return str(int(total)) if total == int(total) else str(total)
                if key == "initial_date":
                    # Jamais avant la vraie date de départ : une coupure plus
                    # ancienne ferait compter des opérations d'avant le départ
                    # restées visibles (corrigé le 11/09/2026).
                    return max(_lendemain(coupure), r["date_initiale"] or "")
            v = r[self.COMPTE_SETTINGS[key]] if r else None
            if v is None or v == "":
                return default
            if isinstance(v, float):
                # 1500.0 doit se relire « 1500 », comme avant.
                return str(int(v)) if v == int(v) else str(v)
            return str(v)
        r = self.conn.execute(
            "SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return r[0] if r else default

    def set_setting(self, key: str, value: str):
        if key in self.COMPTE_SETTINGS and self.compte_id:
            champ = self.COMPTE_SETTINGS[key]
            if champ == "solde_initial":
                try:
                    value = float(value) if value != "" else None
                except (TypeError, ValueError):
                    value = None
            self.conn.execute(
                f"UPDATE comptes SET {champ} = ?, updated_at = ? WHERE id = ?",
                (value, _now_iso(), self.compte_id))
        else:
            self.conn.execute("""
                INSERT INTO settings (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """, (key, value))
        self._commit()
        # Les clés méta-sync ne déclenchent pas d'horodatage récursif.
        if not key.startswith("_meta_"):
            self.conn.execute("""
                INSERT INTO settings (key, value) VALUES ('_meta_settings_updated_at', ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """, (_now_iso(),))
            self._commit()

    # ── Correspondances de libellés ─────────────────────────────────
    def get_alias_libelles(self) -> dict:
        """Correspondances « libellé du relevé → nom voulu », rangées en JSON
        dans les réglages. Elles restent dans la base : ce sont des données
        personnelles, elles n'ont pas leur place dans le code."""
        brut = self.get_setting("alias_libelles", "")
        if not brut:
            return {}
        try:
            data = json.loads(brut)
        except ValueError:
            return {}                  # réglage illisible : on l'ignore
        if not isinstance(data, dict):
            return {}
        return {str(k): str(v) for k, v in data.items()}

    def set_alias_libelles(self, alias: dict):
        self.set_setting("alias_libelles",
                         json.dumps(alias or {}, ensure_ascii=False))

    # ── Lecture tous comptes (export / sauvegarde) ──────────────────
    # Les méthodes ci-dessus ne montrent que le compte de travail, ce qui est
    # le bon comportement à l'écran. Une sauvegarde, elle, doit tout emporter.
    def list_tx_all(self) -> list[sqlite3.Row]:
        return list(self.conn.execute(
            "SELECT * FROM transactions ORDER BY date DESC"))

    def list_recurring_all(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM recurring ORDER BY libelle"))

    def list_budgets_all(self) -> dict[str, dict[str, float]]:
        """{ compte_id : { catégorie : montant } }"""
        res = {}
        for r in self.conn.execute(
                "SELECT compte_id, categorie, montant FROM budgets"):
            res.setdefault(r[0], {})[r[1]] = r[2]
        return res

    def upsert_compte(self, rec: dict):
        """Crée ou met à jour un compte venu d'un fichier d'échange, en
        gardant son identifiant : c'est lui qui relie les opérations."""
        self.conn.execute("""
            INSERT INTO comptes (id, nom, solde_initial, date_initiale, ordre,
                                 archive_jusqua, updated_at)
            VALUES (:id, :nom, :solde_initial, :date_initiale, :ordre,
                    :archive_jusqua, :updated_at)
            ON CONFLICT(id) DO UPDATE SET
                nom = excluded.nom,
                solde_initial = excluded.solde_initial,
                date_initiale = excluded.date_initiale,
                ordre = excluded.ordre,
                archive_jusqua = excluded.archive_jusqua,
                updated_at = excluded.updated_at
        """, {
            "id": rec.get("id"),
            "nom": rec.get("nom") or "Compte",
            "solde_initial": rec.get("solde_initial"),
            "date_initiale": rec.get("date_initiale") or "2025-01-01",
            "ordre": rec.get("ordre") or 0,
            "archive_jusqua": rec.get("archive_jusqua") or None,
            "updated_at": rec.get("updated_at") or _now_iso(),
        })
        self._commit()

    def set_budgets_compte(self, compte_id: str, budgets: dict):
        """Remplace les budgets d'un compte précis (restauration)."""
        self.conn.execute("DELETE FROM budgets WHERE compte_id = ?", (compte_id,))
        for cat, montant in (budgets or {}).items():
            self.conn.execute(
                "INSERT INTO budgets (compte_id, categorie, montant) "
                "VALUES (?, ?, ?)", (compte_id, cat, float(montant)))
        self._commit()

    # ── Synchronisation : tombstones & upserts bruts ────────────────
    def _record_deletion(self, entity: str, id_: str, deleted_at: str = None):
        self.conn.execute("""
            INSERT INTO deletions (entity, id, deleted_at) VALUES (?, ?, ?)
            ON CONFLICT(entity, id) DO UPDATE SET deleted_at = excluded.deleted_at
        """, (entity, id_, deleted_at or _now_iso()))

    def _clear_deletion(self, entity: str, id_: str):
        self.conn.execute(
            "DELETE FROM deletions WHERE entity = ? AND id = ?", (entity, id_))

    def list_deletions(self) -> list[dict]:
        return [dict(r) for r in self.conn.execute(
            "SELECT entity, id, deleted_at FROM deletions")]

    def deletion_map(self) -> dict[tuple, str]:
        return {(r["entity"], r["id"]): r["deleted_at"]
                for r in self.conn.execute(
                    "SELECT entity, id, deleted_at FROM deletions")}

    def upsert_synced(self, entity: str, rec: dict):
        """Insère/remplace un enregistrement venu de la fusion en conservant
        son updated_at d'origine (ne pas réhorodater à « maintenant »)."""
        cols = {
            "transactions": ["id", "compte_id", "date", "date_valeur",
                             "libelle", "libelle_op", "reference", "type",
                             "categorie", "sous_cat", "info", "montant",
                             "pointee", "prevue", "archivee", "virement_lie",
                             "updated_at"],
            "rules": ["id", "pattern", "amount", "categorie", "sous_cat",
                      "no_overwrite", "created_at", "updated_at", "sens"],
            "recurring": ["id", "compte_id", "libelle", "montant", "categorie",
                          "sous_cat", "type", "frequency", "day_of_month",
                          "start_date", "end_date", "actif", "updated_at",
                          "sautees"],
        }[entity]
        vals = {c: rec.get(c) for c in cols}
        if "compte_id" in cols and not vals.get("compte_id"):
            # Fichier d'échange écrit par une version d'avant le multicomptes :
            # ses enregistrements rejoignent le compte de travail.
            vals["compte_id"] = self.compte_id
        if entity == "transactions":
            # Un fichier d'échange écrit par une version antérieure ne connaît
            # ni « prevue » ni « archivee » : sans cela on insérerait NULL
            # dans une colonne déclarée NOT NULL.
            vals["prevue"] = 1 if vals.get("prevue") else 0
            vals["archivee"] = 1 if vals.get("archivee") else 0
            vals["virement_lie"] = vals.get("virement_lie") or ""
        if entity == "recurring":
            # Même précaution : un export d'avant la 1.41.26 n'a pas « sautees ».
            vals["sautees"] = vals.get("sautees") or ""
        placeholders = ", ".join(f":{c}" for c in cols)
        collist = ", ".join(cols)
        self.conn.execute(
            f"INSERT OR REPLACE INTO {entity} ({collist}) VALUES ({placeholders})",
            vals)
        self._clear_deletion(entity, rec.get("id"))

    def delete_synced(self, entity: str, id_: str, deleted_at: str):
        self.conn.execute(f"DELETE FROM {entity} WHERE id = ?", (id_,))
        if entity == "transactions":
            self.conn.execute("DELETE FROM parts_operation WHERE tx_id = ?",
                              (id_,))
        self._record_deletion(entity, id_, deleted_at)

    def replace_budgets(self, budgets: dict, updated_at: str):
        self.conn.execute("DELETE FROM budgets WHERE compte_id = ?",
                          (self.compte_id,))
        for cat, montant in budgets.items():
            self.conn.execute(
                "INSERT INTO budgets (compte_id, categorie, montant) "
                "VALUES (?, ?, ?)", (self.compte_id, cat, float(montant)))
        self.conn.execute("""
            INSERT INTO settings (key, value) VALUES ('_meta_budgets_updated_at', ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """, (updated_at,))
        self._commit()

    # Réglages partagés (solde / date initiale) : application sans ré-horodater.
    SYNCED_SETTINGS = ("initial_balance", "initial_date")

    def apply_settings_synced(self, settings: dict, updated_at: str):
        for k in self.SYNCED_SETTINGS:
            v = settings.get(k)
            if v is None:
                continue
            # Passe par set_setting : ces deux clés appartiennent au compte.
            self.set_setting(k, str(v))
        self.conn.execute("""
            INSERT INTO settings (key, value) VALUES ('_meta_settings_updated_at', ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """, (updated_at,))
        self._commit()
