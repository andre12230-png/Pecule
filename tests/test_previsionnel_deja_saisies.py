"""Le Prévisionnel ne compte plus une échéance déjà saisie ou déjà passée en
banque (contrôle à la main du 16-12-2026).
"""
from datetime import date

from PySide6.QtCore import Qt

from comptesbudget.database import Database
from comptesbudget.recurring import next_occurrence


def _prevues(vue):
    """Les dates des prévisions à venir affichées."""
    modele = vue.forecast_model
    return [modele.item(r, 0).data(Qt.UserRole)[1]
            for r in range(modele.rowCount())]


def _operation(ident, jour):
    return {
        "id": ident, "date": jour, "date_valeur": jour, "libelle": "Alphatel",
        "libelle_op": "ALPHATEL", "reference": "", "type": "Prelevement",
        "categorie": "Abonnements", "sous_cat": "", "info": "",
        "montant": -12.0, "pointee": 0}


def test_les_echeances_deja_saisies_sortent_des_previsions(qapp, tmp_path):
    from comptesbudget.ui.views.previsionnel import PrevisionnelView
    db = Database(str(tmp_path / "t.db"))
    auj = date.today()
    rec = {"id": "r1", "libelle": "Alphatel", "montant": -10.0,
           "categorie": "Abonnements", "sous_cat": "", "type": "Prelevement",
           "frequency": "monthly", "day_of_month": auj.day,
           "start_date": auj.isoformat(), "end_date": None, "actif": 1}
    db.insert_recurring(rec)
    suivante = next_occurrence(rec, auj, auj.day)
    vue = PrevisionnelView(db)
    vue.refresh()
    avant = _prevues(vue)
    assert avant[:2] == [auj.isoformat(), suivante.isoformat()]

    # Celle du jour et celle du mois prochain sont saisies (à un autre
    # montant : la facture a changé).
    db.insert_tx(_operation("a", auj.isoformat()))
    db.insert_tx(_operation("b", suivante.isoformat()))
    vue.refresh()
    assert _prevues(vue) == avant[2:]
    # Le total ne les compte plus non plus.
    attendu = f"{10 * len(avant[2:])},00"
    assert attendu in vue.summary.text().replace(" ", "").replace("\xa0", "")
