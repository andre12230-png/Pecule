"""Règles d'auto-catégorisation des transactions."""
from .utils import deaccent


def texte_des_regles(tx: dict) -> str:
    """Le texte qu'une règle fouille : libellé, libellé d'origine, référence
    et, depuis le 06-11-2026, les informations du relevé (champ « info »).

    Un même organisme verse sous un seul libellé une rente et des
    remboursements de soins ; seule la colonne « Informations
    complementaires » du relevé les distingue (« FRAIS MEDICAUX »). Ce champ
    sert aussi de note : une règle peut donc reconnaître un mot de la note.
    Sans accents ni majuscules, comme la recherche."""
    return deaccent(" ".join([
        (tx.get("libelle") or ""),
        (tx.get("libelle_op") or ""),
        (tx.get("reference") or ""),
        (tx.get("info") or ""),
    ]))


def matches_rule(tx: dict, rule: dict) -> bool:
    # Comparaison sans accents ni majuscules, comme la recherche et les
    # sous-catégories : une règle « Café » doit reconnaître « CAFE DE LA
    # GARE » (les relevés bancaires sont souvent sans accents).
    lib = texte_des_regles(tx)
    pattern = deaccent(rule.get("pattern") or "")
    if not pattern or pattern not in lib:
        return False
    # Sens : '' = les deux ; 'debit' = montants négatifs ; 'credit' = positifs.
    # Évite p. ex. qu'un REMBOURSEMENT Omnishop (+) retombe dans « Shopping ».
    sens = rule.get("sens") or ""
    m = tx.get("montant", 0)
    if sens == "debit" and m >= 0:
        return False
    if sens == "credit" and m <= 0:
        return False
    if rule.get("amount") is not None:
        if abs(abs(m) - rule["amount"]) > 0.005:
            return False
    return True


def regle_qui_s_applique(tx: dict, rules: list[dict]):
    """La règle qui classe cette opération, ou None.

    Priorité : règles avec montant > règles au motif plus long > autres."""
    sorted_rules = sorted(
        rules,
        key=lambda r: (r.get("amount") is not None, len(r.get("pattern", ""))),
        reverse=True,
    )
    for r in sorted_rules:
        if matches_rule(tx, r):
            return r
    return None


def apply_rules_to_tx(tx: dict, rules: list[dict]) -> tuple[bool, dict]:
    """Retourne (modified, updated_fields)."""
    r = regle_qui_s_applique(tx, rules)
    if r is None:
        return False, {}
    if r.get("no_overwrite") and tx.get("categorie") not in ("", "Non classé"):
        return False, {}
    return True, {
        "categorie": r.get("categorie") or tx.get("categorie", "Non classé"),
        "sous_cat":  r.get("sous_cat")  or tx.get("sous_cat", ""),
    }
