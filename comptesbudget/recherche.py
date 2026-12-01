"""Règles communes aux deux recherches (onglet Opérations et Recherche
globale), sans Qt pour pouvoir les tester seules.

Depuis le 04/11/2026, on peut limiter la recherche à un champ : un
utilisateur cherchait une station-service « Total » et retrouvait aussi une
opération dont la NOTE disait « Total de cb ». « Tout » reste le choix de
départ et garde exactement le comportement d'avant.
"""

import re
from typing import Optional

from .utils import deaccent, fmt_date_fr

# Un mot qui a la forme d'un montant avec ses centimes : « 1,03 », « 1.03 ».
# Depuis le 05-11-2026, il ne trouve que les opérations de ce montant exact :
# chercher « 1,03 » trouvait aussi 151,03 €, puisque le texte était cherché
# n'importe où.
_RE_MONTANT = re.compile(r"^\d+[.,]\d{2}$")

# (clé, texte du menu, mots pour la feuille imprimée)
CHAMPS = (
    ("tout", "Tout", ""),
    ("libelle", "Libellé", "dans le libellé"),
    ("note", "Note", "dans la note"),
)


def mots_cherches(saisie: str) -> list[str]:
    """Découpe la saisie en mots, tous requis. Tolère la saisie « comme à
    l'écran » : « -1 234,56 € » fonctionne, le € et le signe sont ignorés
    (les montants sont cherchés en valeur absolue)."""
    brut = (saisie or "").replace("€", " ")
    mots = [m.lstrip("+-") for m in deaccent(brut).split()]
    return [m for m in mots if m]


def texte_cherche(t: dict, champ: str = "tout", globale: bool = False) -> str:
    """Le texte où chercher, sans accents ni majuscules.

    - « libelle » : le libellé et le libellé d'origine de la banque ;
    - « note » : la note seule ;
    - « tout » : libellé, note, référence, date et montant ; la Recherche
      globale (`globale=True`) y ajoute catégorie, sous-catégorie et type,
      comme avant."""
    if champ == "libelle":
        parts = [t.get("libelle", ""), t.get("libelle_op", "")]
    elif champ == "note":
        parts = [t.get("info", "")]
    else:
        m = abs(t.get("montant", 0) or 0)
        parts = [t.get("libelle", ""), t.get("libelle_op", ""),
                 t.get("reference", ""), t.get("info", "")]
        if globale:
            parts += [t.get("categorie", ""), t.get("sous_cat", ""),
                      t.get("type", "")]
            # Opération ventilée : les catégories de ses parts aussi.
            for p in t.get("_parts", ()):
                parts += [p.get("categorie", ""), p.get("sous_cat", "")]
        parts += [t.get("date", ""), fmt_date_fr(t.get("date", "")),
                  f"{m:.2f}", f"{m:.2f}".replace(".", ","), f"{m:g}"]
    return deaccent(" ".join(p or "" for p in parts))


def correspond(t: dict, mots: list[str], champ: str = "tout",
               globale: bool = False, texte: Optional[str] = None) -> bool:
    """Vrai si tous les mots se trouvent dans le champ choisi. Sans mot,
    toute opération correspond.

    `texte` : le résultat de texte_cherche(t, champ, globale), quand
    l'appelant l'a déjà préparé (la Recherche globale le fait une fois pour
    tout l'historique). Les deux recherches DOIVENT passer par cette
    fonction : la Recherche globale avait son propre filtrage, et la
    correction du montant exact ne l'atteignait pas (05-11-2026)."""
    if not mots:
        return True
    if texte is None:
        texte = texte_cherche(t, champ, globale)
    if champ != "tout":
        # Libellé ou note seuls : les montants n'y sont pas cherchés.
        return all(m in texte for m in mots)
    # Le même texte, sans le montant ni la date : pour savoir si un montant
    # cherché est écrit dans le libellé ou la note.
    sans_montant = texte_cherche(t, "libelle") + " " + texte_cherche(t, "note")
    montant = abs(t.get("montant", 0) or 0)
    for m in mots:
        if _RE_MONTANT.match(m):
            # Montant exact (au centime), ou texte écrit tel quel ailleurs.
            if not (abs(float(m.replace(",", ".")) - montant) < 0.005
                    or m in sans_montant):
                return False
        elif m not in texte:
            return False
    return True


def critere_recherche(saisie: str, champ: str) -> str:
    """La ligne « Recherche : … » de la feuille imprimée."""
    ligne = f"Recherche : « {saisie.strip()} »"
    suite = next((s for c, _, s in CHAMPS if c == champ and s), "")
    return f"{ligne}, {suite}" if suite else ligne


def remplir_menu_champs(menu) -> None:
    """Remplit un QComboBox « Chercher dans » (texte affiché, clé en donnée)."""
    for cle, texte, _ in CHAMPS:
        menu.addItem(texte, cle)
