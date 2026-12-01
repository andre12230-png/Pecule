"""Export des opérations vers un fichier CSV que l'on ouvre dans Excel.

Pas de Qt ici : la vue Opérations choisit les lignes (celles qu'elle affiche)
et le fichier ; ce module ne fait qu'écrire.

Réglé pour un Excel français, qui ouvre le fichier d'un double-clic :
- séparateur « ; » (la virgule sert aux décimales) ;
- encodage UTF-8 précédé de sa marque (BOM), sans laquelle Excel lit mal
  les accents ;
- dates JJ/MM/AAAA et montants « 1234,56 » sans espace ni « € », pour
  qu'Excel y voie des dates et des nombres qu'on peut trier et additionner.
"""
import csv

from .accords import pluriel
from .constants import type_affiche
from .utils import fmt_date_fr

ENTETES = ["Date opération", "Date valeur", "Libellé", "Catégorie",
           "Sous-catégorie", "Type", "Référence", "Note",
           "Débit", "Crédit", "Pointée"]

# Un texte qui commence par l'un de ces signes serait pris par Excel pour
# une formule, et calculé à l'ouverture. Les libellés viennent des relevés
# de la banque : on ne laisse pas un tel texte devenir une formule.
_DEBUT_DE_FORMULE = ("=", "+", "-", "@", "\t", "\r")


def _texte(valeur) -> str:
    """Texte d'une cellule, neutralisé s'il ressemble à une formule."""
    s = str(valeur or "")
    if s.startswith(_DEBUT_DE_FORMULE):
        return "'" + s
    return s


def _montant(valeur: float) -> str:
    """-45.3 → « -45,30 » : deux décimales, virgule, rien d'autre."""
    return f"{valeur:.2f}".replace(".", ",")


def ecrire_csv_operations(chemin: str, operations: list[dict]) -> int:
    """Écrit les opérations dans l'ordre reçu. Renvoie leur nombre.

    Comme à l'écran : les dépenses dans « Débit » (en négatif, comme sur un
    relevé), les rentrées dans « Crédit ». La somme des deux colonnes donne
    donc le solde des lignes exportées.

    Quand les lignes portent un solde (onglet Opérations : clé
    « solde_courant »), une dernière colonne « Solde » l'ajoute, vide pour
    une opération qui ne compte pas dans le solde. Sans solde, le format
    reste celui d'avant."""
    avec_solde = any("solde_courant" in t for t in operations)
    # Opération ventilée (parts sous la clé « _parts ») : toujours UNE ligne,
    # au montant total, pour que les sommes et le Solde restent justes dans
    # le tableur ; la Catégorie dit « Ventilée (2 catégories) » et une
    # dernière colonne « Ventilation » détaille les parts. Cette colonne
    # n'apparaît que si l'export compte au moins une opération ventilée.
    avec_parts = any(t.get("_parts") for t in operations)
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        ecrivain = csv.writer(f, delimiter=";", lineterminator="\r\n")
        ecrivain.writerow(ENTETES + (['Solde'] if avec_solde else [])
                          + (['Ventilation'] if avec_parts else []))
        for t in operations:
            montant = t.get("montant") or 0
            parts = t.get("_parts") or []
            if parts:
                n = len(dict.fromkeys(p["categorie"] for p in parts))
                categorie = f"Ventilée ({pluriel(n, 'catégorie', 'catégories')})"
                sous_cat = ""
            else:
                categorie, sous_cat = t.get("categorie"), t.get("sous_cat")
            ecrivain.writerow([
                fmt_date_fr(t.get("date", "")),
                fmt_date_fr(t.get("date_valeur") or t.get("date", "")),
                _texte(t.get("libelle")),
                _texte(categorie),
                _texte(sous_cat),
                # Le type comme à l'écran : « Prélèvement », pas la valeur
                # enregistrée « Prelevement » (contrôle du 04/11/2026).
                _texte(type_affiche((t.get("type") or "").strip())),
                _texte(t.get("reference")),
                _texte(t.get("info")),
                _montant(montant) if montant < 0 else "",
                _montant(montant) if montant > 0 else "",
                "oui" if t.get("pointee") else "non",
            ] + ([_montant(t["solde_courant"])
                  if t.get("solde_courant") is not None else ""]
                 if avec_solde else [])
              + ([_texte(_detail_parts(parts))] if avec_parts else []))
    return len(operations)


def _detail_parts(parts: list[dict]) -> str:
    """« Alimentation : -70,00 ; Maison — Entretien : -30,00 »."""
    return " ; ".join(
        p["categorie"] + (f" — {p['sous_cat']}" if p.get("sous_cat") else "")
        + f" : {_montant(p['montant'])}" for p in parts)
