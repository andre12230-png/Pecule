"""À l'ouverture : « Vous avez N échéances ce mois-ci, pas encore enregistrées ».

Demande d'un utilisateur (01/11/2026) : ne plus avoir à penser au bouton
« 📅 Générer les échéances du mois » du Prévisionnel. Rien ne s'enregistre
tout seul : une échéance peut ne pas passer ce mois-ci, ou arriver par
l'import d'un relevé. Pécule dit combien il en manque, et le bouton ouvre
l'assistant habituel, où l'on voit et coche chaque ligne avant de la créer.

La question n'est posée qu'une fois par mois et par compte, et seulement
s'il y a quelque chose à enregistrer : qui n'utilise pas le Prévisionnel ne
la voit jamais.
"""

from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox

from ..accords import accorde, pluriel
from ..recurring import echeances_du_mois
from ..theme import T
from ..utils import fmt_date_fr, fmt_euro_signe, period_label

# Réglage purement local, comme ceux de « Votre avis » : le préfixe « _meta_ »
# le tient à l'écart de la fusion. Un réglage ordinaire rajeunirait
# l'horodatage des réglages, et ferait gagner ce poste sur l'autre lors d'une
# fusion, pour une simple question déjà posée. On y ajoute l'identifiant du
# compte : chaque compte a ses propres échéances.
CLE_ECHEANCES_PROPOSEES = "_meta_echeances_proposees"

# Au-delà, la boîte deviendrait plus haute que l'écran : on nomme les
# premières et on compte les autres.
LIGNES_MAX = 8


def _cle(db) -> str:
    return f"{CLE_ECHEANCES_PROPOSEES}_{db.compte_id or ''}"


def a_enregistrer(db, aujourdhui: date) -> list[dict]:
    """Échéances du mois en cours (compte de travail) auxquelles aucune
    opération ne correspond encore. Les échéances sautées n'y sont pas."""
    recs = [dict(r) for r in db.list_recurring()]
    if not recs:
        return []
    txs = [dict(r) for r in db.list_tx()]
    return [e for e in echeances_du_mois(recs, txs, aujourdhui.year,
                                         aujourdhui.month,
                                         aujourdhui=aujourdhui)
            if not e["_deja"]]


def doit_proposer(db, aujourdhui: date) -> bool:
    """Vrai à la première ouverture du mois où il manque des échéances."""
    if db.get_setting(_cle(db)) == aujourdhui.isoformat()[:7]:
        return False
    return bool(a_enregistrer(db, aujourdhui))


def noter_proposition(db, aujourdhui: date):
    """La question est notée comme posée, quelle que soit la réponse :
    « Plus tard » ne doit pas la faire revenir à chaque ouverture."""
    db.set_setting(_cle(db), aujourdhui.isoformat()[:7])


def texte_proposition(echeances: list[dict], mois_iso: str) -> str:
    """Le texte de la boîte : combien, pour quel mois, et lesquelles."""
    n = len(echeances)
    lignes = "".join(
        f"• {fmt_date_fr(e['date'])} — {e['libelle']} : "
        f"{fmt_euro_signe(e['montant'])}<br>"
        for e in echeances[:LIGNES_MAX])
    reste = n - LIGNES_MAX
    if reste > 0:
        lignes += f"• et {reste} {accorde(reste, 'autre', 'autres')}<br>"
    # Calculé à part : « n'est » contient une apostrophe, et la glisser dans
    # une f-string aux mêmes guillemets n'est permis qu'à partir de Python
    # 3.12 (Pécule doit rester lisible par Python 3.9).
    verbe = accorde(n, "n'est", "ne sont")
    return (
        f"Vous avez <b>{pluriel(n, 'échéance', 'échéances')}</b> pour "
        f"{period_label(mois_iso).lower()} qui "
        f"{verbe} pas encore "
        f"{accorde(n, 'enregistrée', 'enregistrées')} :<br><br>"
        f"{lignes}<br>"
        "« Voir et créer… » ouvre l'assistant du Prévisionnel : vous y "
        "cochez celles à créer. Rien n'est enregistré sans votre accord.<br><br>"
        f"<span style='color:{T['texte_discret']}'>Cette question n'est posée "
        "qu'une fois par mois.</span>")


def proposer_echeances(fenetre, db, aujourdhui: date) -> bool:
    """Pose la question. Sur « Voir et créer… », affiche le Prévisionnel et
    ouvre son assistant. Renvoie True : une boîte a été montrée."""
    echeances = a_enregistrer(db, aujourdhui)
    noter_proposition(db, aujourdhui)
    boite = QMessageBox(fenetre)
    boite.setWindowTitle("Échéances du mois")
    boite.setIcon(QMessageBox.Information)
    boite.setTextFormat(Qt.RichText)
    boite.setText(texte_proposition(echeances, aujourdhui.isoformat()[:7]))
    voir = boite.addButton("Voir et créer…", QMessageBox.AcceptRole)
    boite.addButton("Plus tard", QMessageBox.RejectRole)
    boite.setDefaultButton(voir)
    boite.exec()
    if boite.clickedButton() is voir:
        fenetre.ecrans.setCurrentWidget(fenetre.prev_view)
        fenetre.prev_view._generer_mois()
    return True
