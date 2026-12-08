"""Moteur de fusion par enregistrement (LWW) — DORMANT depuis la v1.9.5.

Non câblé à l'interface (l'app HTML et sa synchronisation ont été retirées) ;
conservé pour pouvoir fusionner/restaurer un fichier d'échange JSON si besoin.
"""
import base64
import binascii
import hashlib
import json
import math
import os
from datetime import date
from typing import TYPE_CHECKING, Optional

from . import pieces
from .constants import SYNC_PATH, SYNC_VERSION
from .utils import _now_iso

if TYPE_CHECKING:
    from .database import Database

def db_snapshot(db: "Database") -> dict:
    """État complet de la base pour le fichier de synchronisation."""
    return {
        "version": SYNC_VERSION,
        "app": "pecule.py",
        "synced_at": _now_iso(),
        # Tous les comptes : une sauvegarde doit pouvoir tout rendre.
        "comptes":      [dict(r) for r in db.list_comptes()],
        "transactions": [dict(r) for r in db.list_tx_all()],
        "rules":        [dict(r) for r in db.list_rules()],
        "recurring":    [dict(r) for r in db.list_recurring_all()],
        # « budgets » reste celui du compte affiché (lisible par les versions
        # d'avant le multicomptes) ; « budgets_par_compte » porte le reste.
        "budgets":      db.list_budgets(),
        "budgets_par_compte": db.list_budgets_all(),
        "budgets_updated_at": db.get_setting("_meta_budgets_updated_at", ""),
        "settings": {
            "initial_balance": db.get_setting("initial_balance", ""),
            "initial_date":    db.get_setting("initial_date", ""),
        },
        "settings_updated_at": db.get_setting("_meta_settings_updated_at", ""),
        "deletions":    db.list_deletions(),
        # Réglages qui changent les comptes affichés ou les prévisions, à
        # emporter vers une autre installation (audit du 04-11-2026, T03).
        # Les préférences propres à un poste (thème, taille du texte, compte
        # affiché, rappels) n'y sont PAS : elles restent sur ce poste.
        "reglages_partages": _reglages_partages(db),
        # Opérations ventilées (21-11-2026) : {id de l'opération: [parts]}.
        # Partie nouvelle : les versions d'avant l'ignorent, et un fichier
        # d'avant, qui ne l'a pas, ne touche à aucune part.
        "parts_operation": _parts_exportees(db),
        # Factures jointes (08-12-2026) : le contenu de chaque copie, encodé
        # en base64, voyage DANS le fichier (décision de l'auteur : un seul
        # fichier, que les versions d'avant lisent encore en ignorant cette
        # partie). Le nom local de la copie ne voyage pas : il est refait à
        # l'arrivée.
        "pieces_jointes": _pieces_exportees(db),
    }


def _parts_exportees(db: "Database") -> dict:
    """Les parts de chaque opération ventilée, dans leur ordre."""
    champs = ("id", "categorie", "sous_cat", "montant", "note", "updated_at")
    return {tx_id: [{c: p.get(c) for c in champs} for p in parts]
            for tx_id, parts in db.parts_par_operation().items()}


def _pieces_exportees(db: "Database") -> list:
    """Les factures jointes, avec leur contenu. Une copie absente du disque
    (effacée à la main) est laissée de côté : il n'y a rien à emporter."""
    sortie = []
    for row in db.conn.execute(
            "SELECT * FROM pieces_jointes ORDER BY ajoute_le, id"):
        try:
            contenu = db.chemin_piece(row).read_bytes()
        except (ValueError, OSError):
            continue
        sortie.append({
            "id": row["id"], "tx_id": row["tx_id"], "nom": row["nom"],
            # L'empreinte est recalculée : c'est elle que la fusion vérifie.
            "empreinte": hashlib.sha256(contenu).hexdigest(),
            "ajoute_le": row["ajoute_le"], "updated_at": row["updated_at"],
            "contenu": base64.b64encode(contenu).decode("ascii"),
        })
    return sortie


def _reglages_partages(db: "Database") -> dict:
    """Correspondances de libellés, catégories masquées, et lot carte
    annoncé par le dernier relevé de chaque compte."""
    from .csv_import import cle_encours_carte
    encours = {}
    for compte in db.list_comptes():
        brut = db.get_setting(cle_encours_carte(compte["id"]), "")
        try:
            lot = json.loads(brut) if brut else None
        except ValueError:
            lot = None                 # réglage illisible : pas exporté
        if isinstance(lot, dict) and "montant" in lot:
            encours[compte["id"]] = lot
    return {
        "alias_libelles": db.get_alias_libelles(),
        "categories_masquees": db.categories_masquees(),
        "encours_carte_annonce": encours,
    }


def write_sync_file(db: "Database", path: str = SYNC_PATH) -> str:
    """Écrit le snapshot de façon atomique. Retourne le synced_at écrit."""
    snap = db_snapshot(db)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(snap, f, ensure_ascii=False, indent=1, default=str)
    os.replace(tmp, path)
    return snap["synced_at"]


def read_sync_file(path: str = SYNC_PATH) -> Optional[dict]:
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


# Les deux noms sous lesquels Pécule a signé ses exports.
APPS_RECONNUES = ("pecule.py", "comptes_budget.py")
LISTES = ("comptes", "transactions", "rules", "recurring", "deletions",
          "pieces_jointes")
OBJETS = ("budgets", "budgets_par_compte", "settings", "reglages_partages",
          "parts_operation")


def verifier_export(data, comptes_locaux: Optional[set] = None) -> Optional[str]:
    """Ce qui empêche de fusionner ce fichier, en clair, ou None s'il est
    bien formé (audit du 14/10/2026, A02).

    Tout est vérifié AVANT la première écriture : un fichier abîmé au
    milieu laissait sinon une partie de ses changements dans les comptes.
    Les exports de toutes les versions passées restent acceptés : ils
    portent tous « version », et, s'ils sont signés, l'une des deux
    signatures de Pécule."""
    if not isinstance(data, dict) or "version" not in data:
        return "Ce fichier n'est pas un export de Pécule."
    if "app" in data and data["app"] not in APPS_RECONNUES:
        return "Ce fichier n'est pas un export de Pécule."
    for cle in LISTES:
        valeur = data.get(cle)
        if valeur is None:
            continue
        if not isinstance(valeur, list):
            return f"Le fichier est abîmé (partie « {cle} »)."
        for rec in valeur:
            if not isinstance(rec, dict):
                return f"Le fichier est abîmé (partie « {cle} »)."
            if cle != "deletions" and not isinstance(rec.get("id"), str):
                return f"Le fichier est abîmé (partie « {cle} »)."
    for cle in OBJETS:
        valeur = data.get(cle)
        if valeur is not None and not isinstance(valeur, dict):
            return f"Le fichier est abîmé (partie « {cle} »)."
    # La forme est bonne : reste à vérifier les VALEURS. Un montant
    # « invalide » passait, s'enregistrait comme texte et faisait ensuite
    # échouer les calculs (vérification de l'audit du 14/10/2026, A02).
    return (_verifier_valeurs(data) or _verifier_pieces(data)
            or _verifier_comptes(data, comptes_locaux))


def _contenu_piece(rec: dict) -> Optional[bytes]:
    """Le contenu décodé d'une facture de l'export, ou None s'il est
    illisible."""
    try:
        return base64.b64decode(rec.get("contenu"), validate=True)
    except (TypeError, ValueError, binascii.Error):
        return None


def _verifier_pieces(data: dict) -> Optional[str]:
    """La partie « pieces_jointes » : chaque facture doit avoir un nom de
    format accepté (PDF ou image), une opération, et un contenu dont
    l'empreinte est bien celle annoncée. Une seule facture abîmée fait
    refuser tout le fichier : rien n'est écrit (même règle que le reste)."""
    abime = "Le fichier est abîmé (partie « pieces_jointes »)."
    for rec in data.get("pieces_jointes") or []:
        if not all(isinstance(rec.get(c), str) and rec.get(c)
                   for c in ("tx_id", "nom", "empreinte", "contenu")):
            return abime
        if not pieces.extension_acceptee(pieces.nom_sur(rec["nom"])):
            return abime
        contenu = _contenu_piece(rec)
        if contenu is None or                 hashlib.sha256(contenu).hexdigest() != rec["empreinte"]:
            return abime
    return None


def _verifier_comptes(data: dict, comptes_locaux: Optional[set]) -> Optional[str]:
    """Chaque opération, récurrence ou budget du fichier doit appartenir à
    un compte connu : présent dans le fichier ou dans cette base (audit du
    04-11-2026, T02). Une opération rattachée à un compte inexistant
    disparaissait des écrans et des soldes, sans erreur ni suppression.

    `comptes_locaux` : identifiants des comptes de cette base. Un ancien
    export, d'avant le multicomptes, ne porte aucun compte_id : il reste
    accepté (ses opérations rejoignent le compte de travail)."""
    if comptes_locaux is None and "comptes" not in data:
        return None   # aucune liste de comptes pour juger : rien à conclure
    connus = {c.get("id") for c in data.get("comptes") or []}
    connus |= set(comptes_locaux or ())
    rattaches = [(rec.get("compte_id"), _NOMS[partie],
                  rec.get("libelle_op") or rec.get("libelle") or rec.get("id"))
                 for partie in ("transactions", "recurring")
                 for rec in data.get(partie) or []]
    rattaches += [(cid, "un budget", cid)
                  for cid in data.get("budgets_par_compte") or {}]
    for compte_id, quoi, libelle in rattaches:
        if not _vide(compte_id) and compte_id not in connus:
            return (f"Le fichier est abîmé : {quoi} (« {libelle} ») est "
                    "rattaché à un compte inconnu, absent du fichier comme "
                    "de vos comptes.")
    return None


# Pour chaque partie : les champs qui doivent être un montant (obligatoire
# ou facultatif) et ceux qui doivent être une date AAAA-MM-JJ.
_CHAMPS = {
    "transactions": {"montants": ["montant"], "montants_facultatifs": [],
                     "dates": ["date"], "dates_facultatives": ["date_valeur"]},
    "recurring":    {"montants": ["montant"], "montants_facultatifs": [],
                     "dates": ["start_date"],
                     "dates_facultatives": ["end_date"]},
    "rules":        {"montants": [], "montants_facultatifs": ["amount"],
                     "dates": [], "dates_facultatives": []},
    "comptes":      {"montants": [], "montants_facultatifs": ["solde_initial"],
                     "dates": [], "dates_facultatives": ["date_initiale"]},
}
_NOMS = {"transactions": "une opération", "recurring": "une opération "
         "récurrente", "rules": "une règle", "comptes": "un compte"}


def _est_montant(v) -> bool:
    """Un nombre fini. Un nombre écrit en texte (« -12.5 ») est admis : de
    vieux exports l'écrivaient ainsi, et la base le range comme un nombre."""
    if isinstance(v, bool):
        return False                  # True / False ne sont pas des montants
    if isinstance(v, (int, float)):
        return math.isfinite(v)
    if isinstance(v, str):
        # Pas de virgule ni d'espaces autour : la base ne rangerait pas
        # « 12,5 » comme un nombre.
        # Ni « 1_000 » : Python le lit, la base non (contre-vérification).
        if v != v.strip() or "," in v or "_" in v:
            return False
        try:
            return math.isfinite(float(v))
        except ValueError:
            return False
    return False


def _est_date(v) -> bool:
    """Une vraie date écrite AAAA-MM-JJ (le format de toute la base)."""
    if not isinstance(v, str) or len(v) != 10:
        return False
    try:
        date.fromisoformat(v)
    except ValueError:
        return False
    return True


def _vide(v) -> bool:
    return v is None or v == ""


def _en_nombres(partie: str, rec: dict) -> dict:
    """Copie de l'enregistrement dont chaque montant admis devient un vrai
    nombre : le contrôle et la base ne lisent pas les nombres écrits en
    texte de la même façon, la base doit donc toujours recevoir un nombre
    (contre-vérification de l'audit du 14/10/2026, A02)."""
    champs = _CHAMPS[partie]
    rec = dict(rec)
    for c in champs["montants"] + champs["montants_facultatifs"]:
        if not _vide(rec.get(c)):
            rec[c] = float(rec[c])
    return rec


def _verifier_valeurs(data: dict) -> Optional[str]:
    for partie, champs in _CHAMPS.items():
        for rec in data.get(partie) or []:
            quoi = _NOMS[partie]
            libelle = rec.get("libelle_op") or rec.get("libelle") \
                or rec.get("nom") or rec.get("pattern") or rec.get("id")
            for c in champs["montants"]:
                if not _est_montant(rec.get(c)):
                    return (f"Le fichier est abîmé : {quoi} (« {libelle} ») "
                            f"a un montant illisible : {rec.get(c)!r}.")
            for c in champs["montants_facultatifs"]:
                if not _vide(rec.get(c)) and not _est_montant(rec.get(c)):
                    return (f"Le fichier est abîmé : {quoi} (« {libelle} ») "
                            f"a un montant illisible : {rec.get(c)!r}.")
            for c in champs["dates"]:
                if not _est_date(rec.get(c)):
                    return (f"Le fichier est abîmé : {quoi} (« {libelle} ») "
                            f"a une date illisible : {rec.get(c)!r}.")
            for c in champs["dates_facultatives"]:
                if not _vide(rec.get(c)) and not _est_date(rec.get(c)):
                    return (f"Le fichier est abîmé : {quoi} (« {libelle} ») "
                            f"a une date illisible : {rec.get(c)!r}.")
    # Budgets : catégorie → montant ; budgets_par_compte : compte → budgets.
    paquets = [data.get("budgets") or {}]
    for buds in (data.get("budgets_par_compte") or {}).values():
        if not isinstance(buds, dict):
            return "Le fichier est abîmé (partie « budgets_par_compte »)."
        paquets.append(buds)
    for buds in paquets:
        for cat, montant in buds.items():
            if not _est_montant(montant):
                return (f"Le fichier est abîmé : le budget « {cat} » a un "
                        f"montant illisible : {montant!r}.")
    # Réglages d'avant le multicomptes : solde et date de départ.
    reglages = data.get("settings") or {}
    if not _vide(reglages.get("initial_balance")) \
            and not _est_montant(reglages.get("initial_balance")):
        return "Le fichier est abîmé : le solde de départ est illisible."
    if not _vide(reglages.get("initial_date")) \
            and not _est_date(reglages.get("initial_date")):
        return "Le fichier est abîmé : la date de départ est illisible."
    return (_verifier_reglages_partages(data.get("reglages_partages") or {})
            or _verifier_parts(data))


def _verifier_parts(data: dict) -> Optional[str]:
    """La partie « parts_operation » : chaque liste de parts doit être bien
    formée et faire, au centime près, le montant de son opération (quand
    celle-ci est dans le fichier). Rien n'est écrit si ce n'est pas le cas."""
    abime = "Le fichier est abîmé (partie « parts_operation »)."
    montants = {t.get("id"): t.get("montant")
                for t in data.get("transactions") or []}
    for tx_id, parts in (data.get("parts_operation") or {}).items():
        if not isinstance(parts, list) or len(parts) == 1:
            return abime
        for p in parts:
            if (not isinstance(p, dict) or not _est_montant(p.get("montant"))
                    or not isinstance(p.get("categorie"), str)
                    or p.get("categorie") == "Transaction exclue"):
                return abime
        if parts and tx_id in montants and _est_montant(montants[tx_id]):
            somme = sum(round(float(p["montant"]) * 100) for p in parts)
            if somme != round(float(montants[tx_id]) * 100):
                return ("Le fichier est abîmé : les parts d'une opération "
                        "ventilée ne font pas son montant.")
    return None


def _verifier_reglages_partages(partage: dict) -> Optional[str]:
    """La partie « reglages_partages » (T03) : absente des anciens fichiers,
    elle doit avoir la bonne forme quand elle est là."""
    abime = "Le fichier est abîmé (partie « reglages_partages »)."
    alias = partage.get("alias_libelles")
    if alias is not None and not (
            isinstance(alias, dict)
            and all(isinstance(v, str) for v in alias.values())):
        return abime
    masquees = partage.get("categories_masquees")
    if masquees is not None and not (
            isinstance(masquees, list)
            and all(isinstance(c, str) for c in masquees)):
        return abime
    encours = partage.get("encours_carte_annonce")
    if encours is None:
        return None
    if not isinstance(encours, dict):
        return abime
    for lot in encours.values():
        if not isinstance(lot, dict) or not _est_montant(lot.get("montant")):
            return ("Le fichier est abîmé : l'encours carte annoncé a un "
                    "montant illisible.")
        for c in ("debit", "releve"):
            if not _vide(lot.get(c)) and not _est_date(lot.get(c)):
                return ("Le fichier est abîmé : l'encours carte annoncé a "
                        "une date illisible.")
    return None


def _eff_ts(rec: dict, fallback: str) -> str:
    """Horodatage effectif d'un enregistrement distant : son updated_at, sinon
    le synced_at du fichier (compatibilité avec un export sans horodatage)."""
    return rec.get("updated_at") or fallback or "1970-01-01T00:00:00Z"


def merge_remote_into_db(db: "Database", remote: Optional[dict]) -> dict:
    """Fusionne un snapshot distant dans la base : pour chaque enregistrement,
    la version au updated_at le plus récent gagne ; les pierres tombales
    suppriment si elles sont plus récentes que la version locale."""
    stats = {"applied": 0, "deleted": 0, "comptes_retablis": [],
             "pieces_ajoutees": 0}
    if not remote:
        return stats
    raison = verifier_export(remote, {r["id"] for r in db.list_comptes()})
    if raison:
        raise ValueError(raison)
    # Tout ou rien : une erreur en cours de route annule la fusion entière,
    # au lieu d'en laisser une partie que la prochaine écriture rendait
    # définitive (audit du 14/10/2026, A02). Les copies de factures déjà
    # écrites sur le disque sont retirées avec le reste.
    ecrites: list = []
    try:
        with db.batch():
            _fusionner(db, remote, stats, ecrites)
    except BaseException:
        for copie in ecrites:
            try:
                copie.unlink(missing_ok=True)
            except OSError:
                pass
        raise
    return stats


def _fusionner(db: "Database", remote: dict, stats: dict,
               ecrites: Optional[list] = None) -> None:
    """Le corps de la fusion, appelé à l'intérieur d'un db.batch()."""
    fallback = remote.get("synced_at") or ""

    # 0) Les comptes d'abord : une opération ne peut être rattachée qu'à un
    #    compte qui existe. Un fichier écrit avant le multicomptes n'en
    #    contient aucun — ses opérations rejoindront le compte de travail.
    #    Comme pour les opérations, le plus récent l'emporte : les comptes
    #    étaient toujours remplacés, si bien qu'un vieil export défaisait un
    #    archivage ou un solde corrigé depuis (audit du 23/09/2026). Seule
    #    exception : un compte local dont le solde n'a jamais été donné (base
    #    neuve, créée « maintenant ») n'a rien à perdre.
    #
    #    Un compte du fichier ABSENT d'ici est rétabli EN ENTIER. Supprimer
    #    un compte note la suppression de chacune de ses opérations ; ces
    #    notes l'emportaient, et le compte revenait vide (audit du
    #    23/09/2026). Pour ce compte, on les ignore et on les efface.
    comptes_locaux = {r["id"]: dict(r) for r in db.list_comptes()}
    retablis: set[str] = set()
    for c in remote.get("comptes", []) or []:
        if not c.get("id"):
            continue
        c = _en_nombres("comptes", c)
        ts = _eff_ts(c, fallback)
        cur = comptes_locaux.get(c["id"])
        if cur is None:
            retablis.add(c["id"])
            stats["comptes_retablis"].append(c.get("nom") or "Compte")
        if (cur is None or cur.get("solde_initial") is None
                or (cur.get("updated_at") or "") < ts):
            if cur is not None and cur == {**cur, **c, "updated_at": ts}:
                continue          # déjà identique : rien à appliquer
            db.upsert_compte({**c, "updated_at": ts})
            stats["applied"] += 1

    # La comparaison porte sur TOUS les comptes : une opération de l'autre
    # compte ne doit pas passer pour absente et être réécrite à tort.
    local = {
        "transactions": {r["id"]: dict(r) for r in db.list_tx_all()},
        "rules":        {r["id"]: dict(r) for r in db.list_rules()},
        "recurring":    {r["id"]: dict(r) for r in db.list_recurring_all()},
    }
    del_map = db.deletion_map()

    # 1) Enregistrements distants → upsert si plus récents
    appliquees: list[str] = []          # opérations prises dans le fichier
    for entity in ("transactions", "rules", "recurring"):
        for rec in remote.get(entity, []) or []:
            rid = rec.get("id")
            if not rid:
                continue
            ts = _eff_ts(rec, fallback)
            del_ts = del_map.get((entity, rid))
            if rec.get("compte_id") in retablis and del_ts:
                db._clear_deletion(entity, rid)      # cf. étape 0
                del_ts = None
            if del_ts and del_ts >= ts:
                continue  # suppression locale plus récente
            cur = local[entity].get(rid)
            if cur is None or (cur.get("updated_at") or "") < ts:
                db.upsert_synced(entity, {**_en_nombres(entity, rec),
                                          "updated_at": ts})
                stats["applied"] += 1
                if entity == "transactions":
                    appliquees.append(rid)

    # 1 bis) Parts des opérations ventilées : une opération prise dans le
    #    fichier y prend aussi ses parts (aucune = plus ventilée). Un fichier
    #    sans la partie « parts_operation » (d'avant le 21-11-2026) ne
    #    touche à aucune part.
    if "parts_operation" in remote:
        parts_fichier = remote.get("parts_operation") or {}
        for rid in appliquees:
            db._ecrire_parts(rid, parts_fichier.get(rid) or [])

    # 2) Pierres tombales distantes
    for d in remote.get("deletions", []) or []:
        entity = d.get("entity")
        rid = d.get("id")
        dts = d.get("deleted_at") or fallback
        if entity not in local or not rid:
            continue
        cur = local[entity].get(rid)
        if cur is not None and (cur.get("updated_at") or "") < dts:
            db.delete_synced(entity, rid, dts)
            stats["deleted"] += 1
        elif cur is None and dts > del_map.get((entity, rid), ""):
            db._record_deletion(entity, rid, dts)

    # 2 bis) Factures jointes : celles du fichier s'AJOUTENT, après les
    #    opérations (une facture a besoin de la sienne). Aucune facture du
    #    poste n'est retirée ni remplacée (décision de l'auteur, 08-12-2026).
    for rec in remote.get("pieces_jointes") or []:
        copie = db.recevoir_piece(rec, _contenu_piece(rec))
        if copie is not None:
            stats["pieces_ajoutees"] += 1
            if ecrites is not None:
                ecrites.append(copie)

    # 3) Budgets : objet entier, le plus récent l'emporte. Cas particulier :
    #    si la base locale n'a AUCUN budget (base neuve après restauration),
    #    on applique sans condition de date — il n'y a rien à perdre, et une
    #    base créée « maintenant » gagnerait sinon toujours contre un export
    #    plus ancien.
    r_bud_ts = remote.get("budgets_updated_at") or fallback
    l_bud_ts = db.get_setting("_meta_budgets_updated_at", "")
    par_compte = remote.get("budgets_par_compte") or {}
    r_buds = remote.get("budgets") or {}
    plus_recent = bool(r_bud_ts) and r_bud_ts > l_bud_ts
    if par_compte:
        # Fichier écrit par la 1.24.0 ou plus : chaque compte a ses budgets.
        # La décision se prend compte par compte (audit du 04-11-2026, T01) :
        # avant, le vide du seul compte AFFICHÉ autorisait à écraser les
        # budgets de tous les comptes du fichier, même plus récents.
        locaux = db.list_budgets_all()
        for cid, buds in par_compte.items():
            # Fichier plus récent, compte sans aucun budget (rien à perdre)
            # ou compte rétabli : on applique les budgets du fichier.
            if plus_recent or not locaux.get(cid) or cid in retablis:
                db.set_budgets_compte(cid, buds)
        if plus_recent:
            db.set_setting("_meta_budgets_updated_at", r_bud_ts)
        elif not l_bud_ts and r_bud_ts:
            # Base neuve : elle prend la date du fichier. Sinon la date
            # locale, plus récente, reste en place et ne recule jamais.
            db.set_setting("_meta_budgets_updated_at", r_bud_ts)
    elif r_buds and (not db.list_budgets() or plus_recent):
        # Fichier d'avant le multicomptes : ces budgets sont ceux du compte
        # de travail.
        db.replace_budgets(r_buds, r_bud_ts or l_bud_ts)

    # 4) Réglages partagés (solde / date initiale) : le plus récent l'emporte.
    #    Même cas particulier : solde local jamais configuré + solde présent
    #    dans le fichier → on applique sans condition de date.
    #    Seulement pour un fichier d'avant le multicomptes (sans « comptes ») :
    #    depuis, chaque compte porte les siens (étape 0), et ces réglages-ci
    #    — ceux du compte affiché lors de l'export — tombaient sur le compte
    #    affiché à la restauration, fût-ce un autre (audit du 23/09/2026).
    r_set_ts = remote.get("settings_updated_at") or ""
    l_set_ts = db.get_setting("_meta_settings_updated_at", "")
    rset = ({} if remote.get("comptes") else remote.get("settings")) or {}
    l_unset = not db.get_setting("initial_balance")
    r_has = bool(rset.get("initial_balance"))
    if rset and ((l_unset and r_has) or (r_set_ts and r_set_ts > l_set_ts)):
        db.apply_settings_synced(rset, r_set_ts or l_set_ts)
        stats["applied"] += 1

    # 5) Réglages partagés (audit du 04-11-2026, T03), règle choisie par
    #    l'utilisateur : « ne rien écraser ».
    _fusionner_reglages_partages(db, remote.get("reglages_partages") or {},
                                 stats)


def _fusionner_reglages_partages(db: "Database", partage: dict,
                                 stats: dict) -> None:
    from .csv_import import cle_encours_carte

    # Correspondances de libellés : celles du fichier s'ajoutent ; une
    # correspondance déjà définie sur ce poste n'est jamais remplacée.
    alias_fichier = partage.get("alias_libelles") or {}
    if alias_fichier:
        alias = db.get_alias_libelles()
        nouveaux = {k: v for k, v in alias_fichier.items() if k not in alias}
        if nouveaux:
            db.set_alias_libelles({**alias, **nouveaux})
            stats["applied"] += 1

    # Catégories masquées : seulement si ce poste n'en masque aucune (base
    # neuve) ; un choix fait ici n'est pas défait. Masquer n'efface rien.
    masquees = partage.get("categories_masquees") or []
    if masquees and not db.categories_masquees():
        db.set_categories_masquees(masquees)
        stats["applied"] += 1

    # Encours carte annoncé : compte par compte, le relevé le plus récent
    # l'emporte. Un compte inconnu ici est ignoré (rien où le ranger).
    connus = {r["id"] for r in db.list_comptes()}
    for compte_id, lot in (partage.get("encours_carte_annonce") or {}).items():
        if compte_id not in connus:
            continue
        cle = cle_encours_carte(compte_id)
        brut = db.get_setting(cle, "")
        try:
            local = json.loads(brut) if brut else None
        except ValueError:
            local = None
        releve_local = (local.get("releve") or "") if isinstance(local, dict) \
            else ""
        if local is None or not isinstance(local, dict) \
                or (lot.get("releve") or "") > releve_local:
            lot = {**lot, "montant": float(lot["montant"])}
            if lot != local:
                db.set_setting(cle, json.dumps(lot))
                stats["applied"] += 1
