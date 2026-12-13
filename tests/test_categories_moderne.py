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


# ── Étape 2 : titres sur les cartes, boutons dedans ─────────────────────
def test_carte_des_categories_porte_son_titre_et_son_aide(vue):
    titre, aide = vue.titre_categories, vue.aide_categories
    assert titre.text() == "Catégories"
    assert T["moderne_titre"] in titre.styleSheet()
    assert "font-weight: 600" in titre.styleSheet()
    assert "Cliquez sur une catégorie" in aide.text()
    assert T["moderne_discret"] in aide.styleSheet()
    for w in (titre, aide):
        assert vue.carte_categories.isAncestorOf(w)


def test_bouton_categories_proposees_en_bas_de_sa_carte(vue):
    assert vue.carte_categories.isAncestorOf(vue.btn_masquer)
    bas_tableau = vue.cats_table.mapTo(vue, vue.cats_table.rect().bottomLeft())
    haut_bouton = vue.btn_masquer.mapTo(vue, vue.btn_masquer.rect().topLeft())
    assert haut_bouton.y() >= bas_tableau.y()


def test_titre_de_la_categorie_choisie_et_son_resume(vue, qapp):
    assert vue.cat_title.text() == "Sélectionnez une catégorie"
    assert vue.cat_resume.text() == ""
    _choisir(vue, "Alimentation")
    qapp.processEvents()
    assert vue.cat_title.text() == "Alimentation"
    assert vue.cat_resume.text() == "2 opérations  ·  total -100,00\xa0€"
    assert T["moderne_titre"] in vue.cat_title.styleSheet()
    assert T["moderne_discret"] in vue.cat_resume.styleSheet()
    for w in (vue.cat_title, vue.cat_resume):
        assert vue.carte_operations.isAncestorOf(w)


def test_recategoriser_en_haut_a_droite_de_la_carte(vue, qapp):
    _choisir(vue, "Alimentation")
    qapp.processEvents()
    b = vue.btn_recat
    assert vue.carte_operations.isAncestorOf(b)
    # Au-dessus du tableau, à droite du titre.
    haut_tableau = vue.tx_table.mapTo(vue, vue.tx_table.rect().topLeft())
    assert b.mapTo(vue, b.rect().bottomLeft()).y() <= haut_tableau.y()
    titre = vue.cat_title.mapTo(vue, vue.cat_title.rect().topRight())
    assert b.mapTo(vue, b.rect().topLeft()).x() > titre.x()
    # Le nom du bouton reste celui que cite la notice.
    assert "Recatégoriser toutes ces opérations" in b.text()


def test_note_sur_la_date_en_gris_discret(vue):
    assert T["moderne_discret"] in vue.info_date.styleSheet()


def test_la_carte_des_operations_prend_la_place_gagnee(vue, qapp):
    """Plus de largeur pour le libellé des opérations : la liste des
    catégories s'en tient à ce qu'il lui faut."""
    vue.resize(1600, 600)
    qapp.processEvents()
    assert vue.carte_operations.width() > 2.5 * vue.carte_categories.width()


def test_en_sombre_les_titres_prennent_les_couleurs_du_sombre(qapp, tmp_path):
    """Les styles se lisent à la création de l'écran, pas au chargement du
    module : sinon l'écran garderait les couleurs du clair."""
    from comptesbudget import theme
    from comptesbudget.theme import SOMBRE
    from comptesbudget.ui.views.categories import CategoriesView
    theme.choisir_theme("sombre")
    try:
        v = CategoriesView(Database(str(tmp_path / "s.db")))
        assert SOMBRE["moderne_titre"] in v.cat_title.styleSheet()
        assert SOMBRE["moderne_discret"] in v.aide_categories.styleSheet()
        assert SOMBRE["moderne_fond"] in v.styleSheet()
    finally:
        theme.choisir_theme("clair")


