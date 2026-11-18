"""Solde courant : le solde du compte après chaque opération.

Module sans Qt, pour pouvoir le tester seul.

Règles (les mêmes que le Bilan, voir `Database.soldes_compte`) :
  • on part du solde de départ du compte ;
  • les « Transaction exclue » ne comptent pas (leur solde reste vide) ;
  • tout ce qui précède la date de départ ne compte pas non plus (la date
    qui sert est la date de VALEUR, celle où la banque débite vraiment) ;
  • ici, contrairement au « Solde en banque » du Bilan, les opérations non
    pointées et celles des jours à venir comptent : c'est le solde « final »,
    tel que le compte sera quand tout sera passé.
"""

CATEGORIE_EXCLUE = "Transaction exclue"


def _jour_valeur(t: dict) -> str:
    return t.get("date_valeur") or t.get("date") or ""


def calculer_soldes_courants(operations: list[dict], solde_depart: float,
                             date_depart: str, mode: str = "valeur") -> dict:
    """Renvoie {id de l'opération: solde après elle}.

    `mode` : "valeur" ou "operation", l'ordre dans lequel on les empile. Le
    solde final est le même dans les deux cas ; seuls les soldes
    intermédiaires changent. À date égale, l'ordre est celui de la date
    d'opération puis de l'identifiant : stable d'un affichage à l'autre."""
    retenues = []
    for t in operations:
        if t.get("categorie") == CATEGORIE_EXCLUE:
            continue
        if _jour_valeur(t) < date_depart:
            continue
        retenues.append(t)

    def cle(t):
        principale = _jour_valeur(t) if mode == "valeur" else (t.get("date") or "")
        return (principale, t.get("date") or "", str(t.get("id", "")))

    retenues.sort(key=cle)
    soldes = {}
    courant = float(solde_depart or 0.0)
    for t in retenues:
        courant += t.get("montant", 0) or 0
        soldes[t["id"]] = round(courant, 2)
    return soldes


def solde_final(operations: list[dict], solde_depart: float,
                date_depart: str) -> float:
    """Solde de départ + toutes les opérations qui comptent (voir plus haut)."""
    total = float(solde_depart or 0.0)
    for t in operations:
        if t.get("categorie") == CATEGORIE_EXCLUE or _jour_valeur(t) < date_depart:
            continue
        total += t.get("montant", 0) or 0
    return round(total, 2)
