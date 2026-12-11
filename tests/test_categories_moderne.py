"""Essai de design moderne de l'écran Catégories (branche essai-design-moderne,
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
    from comptesbudget.ui.views.categories import CategoriesView
    db = Database(str(tmp_path / "comptes.db"))
    db.set_solde_initial(1000.0, "2026-01-01")
    base = {"compte_id": db.compte_id, "libelle_op": "", "reference": "",
            "info": "", "type": "Carte bancaire", "pointee": 1,
            "sous_cat": ""}
    for i, (cat, m) in enumerate((("Alimentation", -80.0),
                                  ("Alimentation", -20.0),
                                  ("Loisirs", -30.0),
                                  ("Revenus", 500.0))):
        db.insert_tx({**base, "id": f"t{i}", "date": "2026-03-05",
                      "date_valeur": "2026-03-05", "montant": m,
                      "libelle": f"Achat {i}", "categorie": cat})
    v = CategoriesView(db)
    v.period = "2026-03"
    v.setAttribute(Qt.WA_DontShowOnScreen, True)
    v.resize(1100, 600)
    v.show()
    v.refresh()
    qapp.processEvents()
    yield v
    v.deleteLater()


def _choisir(vue, cat: str):
    m = vue.cats_model
    r = next(r for r in range(m.rowCount())
             if m.item(r, 0).data(Qt.UserRole) == cat)
    vue.cats_table.selectRow(r)
    vue._on_cat_clicked(m.index(r, 0))


# ── Étape 1 : fond gris pâle, deux cartes blanches ──────────────────────
def test_fond_gris_pale(vue):
    assert vue.objectName() == "categoriesModerne"
    assert T["moderne_fond"] in vue.styleSheet()


@pytest.mark.parametrize("nom_carte, nom_tableau", [
    ("carte_categories", "cats_table"),
    ("carte_operations", "tx_table"),
])
def test_chaque_tableau_dans_une_carte_blanche(vue, nom_carte, nom_tableau):
    carte = getattr(vue, nom_carte)
    assert isinstance(carte, QFrame)
    assert carte.isAncestorOf(getattr(vue, nom_tableau))
    assert T["moderne_carte"] in carte.styleSheet()
    assert "border-radius: 12px" in carte.styleSheet()


@pytest.mark.parametrize("nom_tableau", ["cats_table", "tx_table"])
def test_tableaux_sans_quadrillage_ni_cadre(vue, nom_tableau):
    t = getattr(vue, nom_tableau)
    assert not t.showGrid()
    assert t.frameShape() == QFrame.NoFrame
    assert t.alternatingRowColors()
    # En-têtes gris, sans relief, comme dans les Opérations et le Budget.
    assert T["moderne_discret"] in t.styleSheet()


def test_liste_des_categories_aux_lignes_plus_hautes(vue):
    assert vue.cats_table.verticalHeader().defaultSectionSize() >= 34

