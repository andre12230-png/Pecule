"""Essai de design moderne de l'écran Prévisionnel (branche
essai-design-moderne, 12-12-2026), sur le modèle des Catégories.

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
    from comptesbudget.ui.views.previsionnel import PrevisionnelView
    db = Database(str(tmp_path / "comptes.db"))
    db.set_solde_initial(1000.0, "2026-01-01")
    for i, (lib, m, cat) in enumerate((("Salaire", 1500.0, "Revenus"),
                                       ("Loyer", -600.0, "Logement"))):
        db.insert_recurring({
            "id": f"r{i}", "libelle": lib, "montant": m, "categorie": cat,
            "sous_cat": "", "type": "Virement", "frequency": "monthly",
            "day_of_month": 5, "start_date": "2026-01-05", "end_date": None,
            "actif": 1})
    v = PrevisionnelView(db)
    v.setAttribute(Qt.WA_DontShowOnScreen, True)
    v.resize(1100, 700)
    v.show()
    v.refresh()
    qapp.processEvents()
    yield v
    v.deleteLater()


# ── Fond gris pâle, deux cartes blanches ────────────────────────────────
def test_fond_gris_pale(vue):
    assert vue.objectName() == "previsionnelModerne"
    assert T["moderne_fond"] in vue.styleSheet()


@pytest.mark.parametrize("nom_carte, nom_tableau", [
    ("carte_recurrentes", "table"),
    ("carte_previsions", "forecast_table"),
])
def test_chaque_tableau_dans_une_carte_blanche(vue, nom_carte, nom_tableau):
    carte = getattr(vue, nom_carte)
    assert isinstance(carte, QFrame)
    assert carte.isAncestorOf(getattr(vue, nom_tableau))
    assert T["moderne_carte"] in carte.styleSheet()
    assert "border-radius: 12px" in carte.styleSheet()


@pytest.mark.parametrize("nom_tableau", ["table", "forecast_table"])
def test_tableaux_sans_quadrillage_ni_cadre(vue, nom_tableau):
    t = getattr(vue, nom_tableau)
    assert not t.showGrid()
    assert t.frameShape() == QFrame.NoFrame
    assert t.alternatingRowColors()
    assert T["moderne_discret"] in t.styleSheet()


# ── Titres sur les cartes, boutons dedans ───────────────────────────────
@pytest.mark.parametrize("carte, titre, texte", [
    ("carte_recurrentes", "titre_recurrentes", "Opérations récurrentes"),
    ("carte_previsions", "titre_previsions", "Prévisions des 12 prochains mois"),
])
def test_chaque_carte_porte_son_titre(vue, carte, titre, texte):
    lbl = getattr(vue, titre)
    assert lbl.text() == texte
    assert T["moderne_titre"] in lbl.styleSheet()
    assert "font-weight: 600" in lbl.styleSheet()
    assert getattr(vue, carte).isAncestorOf(lbl)


def test_aides_grises_sous_les_titres(vue):
    for carte, aide in (("carte_recurrentes", vue.aide_recurrentes),
                        ("carte_previsions", vue.aide_previsions)):
        assert aide.text()
        assert T["moderne_discret"] in aide.styleSheet()
        assert getattr(vue, carte).isAncestorOf(aide)


@pytest.mark.parametrize("carte, boutons", [
    ("carte_recurrentes", ("btn_new", "btn_edit", "btn_del", "btn_prefill")),
    ("carte_previsions", ("btn_sauter", "btn_mois")),
])
def test_boutons_dans_la_carte_qu_ils_reglent(vue, carte, boutons):
    c = getattr(vue, carte)
    for nom in boutons:
        assert c.isAncestorOf(getattr(vue, nom)), nom


@pytest.mark.parametrize("bouton, tableau", [
    ("btn_new", "table"), ("btn_sauter", "forecast_table")])
def test_boutons_au_dessus_de_leur_tableau(vue, bouton, tableau):
    b, t = getattr(vue, bouton), getattr(vue, tableau)
    assert (b.mapTo(vue, b.rect().bottomLeft()).y()
            <= t.mapTo(vue, t.rect().topLeft()).y())


@pytest.mark.parametrize("gauche, droite", [
    ("btn_new", "btn_edit"), ("btn_edit", "btn_del"),
    ("btn_del", "btn_prefill"), ("btn_sauter", "btn_mois")])
def test_un_peu_d_air_entre_les_boutons(vue, gauche, droite):
    """Vu sur l'aperçu du 12-12-2026 : les boutons d'un en-tête se
    touchaient (la ligne héritait de l'espacement nul de la carte)."""
    g, d = getattr(vue, gauche), getattr(vue, droite)
    fin_g = g.mapTo(vue, g.rect().topRight()).x()
    debut_d = d.mapTo(vue, d.rect().topLeft()).x()
    assert debut_d - fin_g >= 5


def test_noms_des_boutons_cites_par_la_notice_inchanges(vue):
    assert "Nouvelle opération récurrente" in vue.btn_new.text()
    assert "Pré-remplir depuis l'historique" in vue.btn_prefill.text()
    assert "Générer les échéances du mois" in vue.btn_mois.text()


# ── Total en bas de la carte, sans encadré bleu ─────────────────────────
def test_total_en_bas_de_la_carte_des_previsions(vue):
    s = vue.summary
    assert vue.carte_previsions.isAncestorOf(s)
    bas_tableau = vue.forecast_table.mapTo(
        vue, vue.forecast_table.rect().bottomLeft())
    assert s.mapTo(vue, s.rect().topLeft()).y() >= bas_tableau.y()
    assert T["info_fond"] not in s.styleSheet()
    assert "Entrées :" in s.text() and "Net :" in s.text()


def test_au_format_demi_ecran_les_boutons_tiennent(qapp, tmp_path):
    """1 064 px pour l'onglet dans une fenêtre de 1 280 px : aucun bouton
    ne se tasse sous la largeur de son texte."""
    from comptesbudget.ui.views.previsionnel import PrevisionnelView
    v = PrevisionnelView(Database(str(tmp_path / "d.db")))
    v.setAttribute(Qt.WA_DontShowOnScreen, True)
    v.resize(1064, 700)
    v.show()
    v.refresh()
    qapp.processEvents()
    try:
        for b in (v.btn_new, v.btn_edit, v.btn_del, v.btn_prefill,
                  v.btn_sauter, v.btn_mois):
            assert b.width() >= b.sizeHint().width(), b.text()
    finally:
        v.deleteLater()


def test_en_sombre_les_titres_prennent_les_couleurs_du_sombre(qapp, tmp_path):
    from comptesbudget import theme
    from comptesbudget.theme import SOMBRE
    from comptesbudget.ui.views.previsionnel import PrevisionnelView
    theme.choisir_theme("sombre")
    try:
        v = PrevisionnelView(Database(str(tmp_path / "s.db")))
        assert SOMBRE["moderne_titre"] in v.titre_previsions.styleSheet()
        assert SOMBRE["moderne_discret"] in v.aide_recurrentes.styleSheet()
        assert SOMBRE["moderne_fond"] in v.styleSheet()
    finally:
        theme.choisir_theme("clair")
