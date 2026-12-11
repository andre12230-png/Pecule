"""Essai de design moderne de l'écran Budget (branche essai-design-moderne,
proposition acceptée par l'auteur le 11-12-2026).

Chaque test a été écrit avant la modification et vu en échec. Données
inventées.
"""
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame

from comptesbudget.database import Database
from comptesbudget.theme import T


@pytest.fixture
def vue(qapp, tmp_path):
    from comptesbudget.ui.views.budget import BudgetView
    db = Database(str(tmp_path / "comptes.db"))
    db.set_solde_initial(1000.0, "2026-01-01")
    base = {"compte_id": db.compte_id, "libelle_op": "", "reference": "",
            "info": "", "type": "Carte bancaire", "pointee": 1,
            "sous_cat": ""}
    for i, (cat, m) in enumerate((("Alimentation", -300.0),
                                  ("Loisirs", -130.0),
                                  ("Logement", -90.0),
                                  ("Santé", -40.0))):
        db.insert_tx({**base, "id": f"t{i}", "date": "2026-03-05",
                      "date_valeur": "2026-03-05", "montant": m,
                      "libelle": f"Achat {i}", "categorie": cat})
    db.set_budget("Alimentation", 400.0)    # 75 %
    db.set_budget("Loisirs", 100.0)         # 130 %, dépassé
    db.set_budget("Logement", 100.0)        # 90 %, proche
    # Santé : des dépenses, pas de budget.
    v = BudgetView(db)
    v.period = "2026-03"
    v.setAttribute(Qt.WA_DontShowOnScreen, True)
    v.resize(1000, 500)
    v.show()
    v.refresh()
    qapp.processEvents()
    yield v
    v.deleteLater()


def _ligne(vue, cat: str) -> int:
    m = vue.model
    return next(r for r in range(m.rowCount()) if m.item(r, 0).text() == cat)


def _jauge(vue, cat: str):
    return vue.table.indexWidget(vue.model.index(_ligne(vue, cat), 3))


# ── Étape 1 : fond gris pâle, tableau dans une carte blanche ────────────
def test_fond_gris_et_tableau_dans_une_carte_blanche(vue):
    assert vue.objectName() == "budgetModerne"
    assert T["moderne_fond"] in vue.styleSheet()
    carte = vue.carte
    assert isinstance(carte, QFrame)
    assert carte.objectName() == "carteBudget"
    assert carte.isAncestorOf(vue.table)
    assert T["moderne_carte"] in carte.styleSheet()
    assert "border-radius: 12px" in carte.styleSheet()


def test_tableau_sans_quadrillage_ni_cadre(vue):
    t = vue.table
    assert not t.showGrid()
    assert t.frameShape() == QFrame.NoFrame
    # En-têtes gris, sans relief, comme dans les Opérations.
    assert T["moderne_discret"] in t.styleSheet()
