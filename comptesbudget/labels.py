"""Nettoyage et profilage des libellés de transactions."""
import re
from collections import Counter
from statistics import median
from typing import Optional

from .utils import deaccent

# Mots passe-partout des relevés bancaires : seuls, ils ne désignent aucun
# commerçant. Un libellé qui se réduit à cela après nettoyage a perdu sa seule
# information distinctive (cf. clean_libelle).
MOTS_PASSE_PARTOUT = {
    "vir", "virement", "prlv", "prelevement", "prelvt", "prel", "cb", "carte",
    "paiement", "pmt", "achat", "retrait", "depot", "dab", "facture", "fact",
    "ech", "echeance", "remise", "cheque", "chq", "sepa", "avoir", "frais",
    "operation", "op", "de", "du", "des", "la", "le", "les", "vers", "pour",
    "par", "sur", "et", "a", "au", "aux", "en",
}

# Sigles à conserver en majuscules lors de la normalisation des libellés.
LIBELLE_ACRONYMS = {
    "BPCE", "SFR", "EDF", "GDF", "FDJ", "DGFIP", "CPAM", "ACM", "IARD",
    "BTP", "SAS", "SARL", "SNCF", "RATP", "CAF", "CIC", "LCL", "BNP", "SG",
    "GMF", "MAAF", "MAIF", "AXA", "CB", "DAB", "SIV", "QPF", "BDA", "TI",
    "GC", "RE", "EI", "KFC", "TGV", "VTC", "SAV", "RSI", "URSSAF", "CMU",
    "RIB", "CCP", "SAUR", "APRR", "EI", "SA", "SEPA", "TVA",
}

# Petits mots laissés en minuscules, sauf en tête du libellé : « Pharmacie
# du Centre » et non « Pharmacie Du Centre » (relecture du 30/09/2026).
PETITS_MOTS = {"de", "du", "des", "la", "le", "les", "et", "à", "a", "au",
               "aux", "en", "sur", "sous", "par", "pour", "chez"}


# Correspondances « ce qu'écrit la banque » → « le nom que je veux voir ».
# Un relevé porte souvent la raison sociale du commerce, pas l'enseigne connue.
# Ce dictionnaire reste VIDE dans le code : ces correspondances nomment les
# commerces où l'on passe, elles sont personnelles et vivent dans la base
# (réglage « alias_libelles »). charger_alias() les installe au démarrage.
_ALIAS: dict[str, str] = {}


def charger_alias(alias: Optional[dict]) -> None:
    """Installe les correspondances de libellés utilisées par clean_libelle.

    Les clés sont comparées sans accent ni casse, pour qu'une même
    correspondance vaille quelle que soit la façon dont la banque écrit."""
    _ALIAS.clear()
    for source, cible in (alias or {}).items():
        cle = deaccent(str(source)).upper().strip()
        valeur = str(cible).strip()
        if cle and valeur:
            _ALIAS[cle] = valeur


# « ENVOI WERO » en tête d'un libellé de banque, majuscules ou non, espaces
# multiples tolérés. Seul l'envoi est visé : un virement Wero reçu n'est pas
# touché.
_PREFIXE_WERO = re.compile(r"^\s*envoi\s+wero\s+", re.IGNORECASE)


def sans_prefixe_wero(libelle: str) -> str:
    """Retire « ENVOI WERO » du début d'un libellé : « ENVOI WERO JEAN
    EXEMPLE » devient « JEAN EXEMPLE », le nom du destinataire.

    Ne sert qu'au libellé AFFICHÉ, à l'import : le libellé d'origine de la
    banque est gardé dans libelle_op, que lisent les règles, la recherche et
    la détection des doublons. Ne rend jamais un libellé vide."""
    s = libelle or ""
    reste = _PREFIXE_WERO.sub("", s).strip()
    return reste if reste and reste != s.strip() else s.strip()


def _smart_titlecase(s: str) -> str:
    """Met un libellé en casse « propre » (Titre) tout en conservant les
    sigles connus ou les courtes suites de consonnes (SFR, EDF, BPCE…), et
    en laissant les petits mots en minuscules hors de la tête (« du »,
    « d'Artois »).

    Le résultat ne dépend pas de la casse d'origine : les clés anti-doublon
    de l'import le recalculent des deux côtés (relevé et base)."""
    out = []
    for i, w in enumerate(s.split()):
        wu = w.upper()
        wl = w.lower()
        core = re.sub(r"[^A-Za-zÀ-ÿ]", "", w)
        if wu in LIBELLE_ACRONYMS:
            out.append(wu)
        elif i > 0 and wl in PETITS_MOTS:
            out.append(wl)
        elif i > 0 and len(w) > 2 and wl[:2] in ("d'", "l'"):
            out.append(wl[:2] + w[2:3].upper() + w[3:].lower())
        elif w.isupper() and len(core) <= 3 and not re.search(r"[AEIOUYaeiouy]", core):
            out.append(wu)
        else:
            out.append(w[:1].upper() + w[1:].lower())
    return " ".join(out)


def clean_libelle(raw: str) -> str:
    """Forme canonique d'un libellé : retire dates, numéros de magasin /
    références et suffixes web (.fr/.com), puis normalise la casse.

    Déterministe : deux variantes du même commerçant (« SUPERETTE 3193 » et
    « superette 3852 ») produisent le même résultat (« Superette ») et fusionnent."""
    s = raw or ""
    s = re.sub(r"\.(fr|com|net|org|eu)\b", " ", s, flags=re.IGNORECASE)  # web
    s = re.sub(r"\S*\d\S*", " ", s)            # tout token contenant un chiffre
    s = re.sub(r"[°ºªN]{0,1}[°º]", " ", s)     # symboles ° résiduels
    s = re.sub(r"[^\wÀ-ÿ&'\-]", " ", s)        # ponctuation → espace (garde & ' -)
    # Retire les tokens de bruit isolés (n°, no, restes d'une lettre)
    toks = [t for t in s.split() if t.lower() not in {"n", "no", "°"}]
    s = " ".join(toks)
    s = re.sub(r"\s+", " ", s).strip()
    if not s:
        return (raw or "").strip()             # ne jamais vider un libellé
    # Correspondance personnelle : le relevé porte la raison sociale du
    # commerce, on lui substitue le nom de l'enseigne (cf. charger_alias).
    # Appliquée ici, elle vaut aussi pour les clés d'identité de l'import :
    # ancien et nouveau nom désignent la même opération, donc pas de doublon.
    remplacement = _ALIAS.get(deaccent(s).upper())
    if remplacement is not None:
        return _smart_titlecase(remplacement)
    # Si le nettoyage ne laisse que des mots passe-partout (« VIR 123456 » →
    # « Vir »), le numéro retiré était la seule chose qui distinguait cette
    # opération : deux virements sans rapport porteraient le même libellé et
    # seraient pris l'un pour l'autre — y compris par la détection de
    # doublons à l'import. On conserve alors le libellé d'origine.
    if all(deaccent(t) in MOTS_PASSE_PARTOUT for t in s.split()):
        return _smart_titlecase((raw or "").strip())
    return _smart_titlecase(s)


def build_libelle_profiles(txs: list[dict], key_fn=None) -> dict[str, dict]:
    """Construit, pour chaque libellé déjà saisi, son profil le plus probable :
    catégorie et type les plus fréquents, montant médian et signe dominant.
    Sert au pré-remplissage automatique des formulaires.

    La sous-catégorie est la plus RÉCENTE parmi les opérations de la
    catégorie retenue (date la plus tardive) : la plus fréquente de tout
    l'historique ramenait un ancien classement abandonné depuis, et pouvait
    venir d'une autre catégorie (contrôle du 16-12-2026).

    `key_fn` permet d'indexer sur une forme normalisée du libellé (ex.
    `clean_libelle`) pour rapprocher des variantes brutes à l'import."""
    norm = key_fn or (lambda s: (s or "").strip())
    data: dict[str, dict] = {}
    for t in txs:
        lbl = (t.get("libelle") or "").strip()
        if not lbl:
            continue
        key = norm(lbl)
        if not key:
            continue
        d = data.setdefault(key, {
            "cat": Counter(), "sub": {}, "type": Counter(), "amounts": [],
        })
        if t.get("categorie"):
            d["cat"][t["categorie"]] += 1
        # Par catégorie : la sous-catégorie de l'opération la plus récente.
        # À date égale, la dernière de la liste l'emporte.
        cat = t.get("categorie") or ""
        date_op = t.get("date") or ""
        connue = d["sub"].get(cat)
        if connue is None or date_op >= connue[0]:
            d["sub"][cat] = (date_op, t.get("sous_cat") or "")
        if t.get("type"):
            d["type"][t["type"]] += 1
        d["amounts"].append(float(t.get("montant", 0)))

    profiles: dict[str, dict] = {}
    for lbl, d in data.items():
        amounts = d["amounts"]
        med = round(median(amounts), 2) if amounts else 0.0
        categorie = d["cat"].most_common(1)[0][0] if d["cat"] else ""
        profiles[lbl] = {
            "categorie": categorie,
            "sous_cat":  d["sub"].get(categorie, ("", ""))[1],
            "type":      d["type"].most_common(1)[0][0] if d["type"] else "",
            "montant":   med,
        }
    return profiles
