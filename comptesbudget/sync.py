"""Moteur de fusion par enregistrement (LWW) — DORMANT depuis la v1.9.5.

Non câblé à l'interface (l'app HTML et sa synchronisation ont été retirées) ;
conservé pour pouvoir fusionner/restaurer un fichier d'échange JSON si besoin.
"""
import json
import math
import os
from datetime import date
from typing import TYPE_CHECKING, Optional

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
LISTES = ("comptes", "transactions", "rules", "recurring", "deletions")
OBJETS = ("budgets", "budgets_par_compte", "settings")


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
    return _verifier_valeurs(data) or _verifier_comptes(data, comptes_locaux)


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
    return None


def _eff_ts(rec: dict, fallback: str) -> str:
    """Horodatage effectif d'un enregistrement distant : son updated_at, sinon
    le synced_at du fichier (compatibilité avec un export sans horodatage)."""
    return rec.get("updated_at") or fallback or "1970-01-01T00:00:00Z"


def merge_remote_into_db(db: "Database", remote: Optional[dict]) -> dict:
    """Fusionne un snapshot distant dans la base : pour chaque enregistrement,
    la version au updated_at le plus récent gagne ; les pierres tombales
    suppriment si elles sont plus récentes que la version locale."""
    stats = {"applied": 0, "deleted": 0, "comptes_retablis": []}
    if not remote:
        return stats
    raison = verifier_export(remote, {r["id"] for r in db.list_comptes()})
    if raison:
        raise ValueError(raison)
    # Tout ou rien : une erreur en cours de route annule la fusion entière,
    # au lieu d'en laisser une partie que la prochaine écriture rendait
    # définitive (audit du 14/10/2026, A02).
    with db.batch():
        _fusionner(db, remote, stats)
    return stats


def _fusionner(db: "Database", remote: dict, stats: dict) -> None:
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
