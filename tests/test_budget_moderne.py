"""Essai de design moderne de l'écran Budget (branche essai-design-moderne,
proposition acceptée par l'auteur le 11-12-2026).

Chaque test a été écrit avant la modification et vu en échec. Données
inventées.
"""
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame

from comptesbudget import theme
from comptesbudget.database import Database
from comptesbudget.theme import CLAIR, SOMBRE, T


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


# ── Étape 2 : barre fine, pourcentage écrit à côté ──────────────────────
def test_une_jauge_fine_par_ligne(vue):
    from comptesbudget.ui.views.budget import JaugeBudget
    for r in range(vue.model.rowCount()):
        assert isinstance(vue.table.indexWidget(vue.model.index(r, 3)),
                          JaugeBudget)
    j = _jauge(vue, "Alimentation")
    # Barre fine (8 px), arrondie.
    assert j.piste.height() == 8
    assert "border-radius: 4px" in j.piste.styleSheet()


def test_pourcentage_a_cote_de_la_barre_pas_dedans(vue):
    j = _jauge(vue, "Alimentation")
    assert j.texte() == "75\xa0%"
    assert not j.piste.isAncestorOf(j.etiquette)
    # Le chiffre ne recouvre pas la barre : il est à sa droite.
    assert j.etiquette.geometry().left() >= j.piste.geometry().right()


def test_longueur_de_la_barre_suit_le_pourcentage(vue):
    assert _jauge(vue, "Alimentation").longueur() == pytest.approx(0.75)
    assert _jauge(vue, "Logement").longueur() == pytest.approx(0.90)
    # Dépassé : la barre est pleine, pas plus.
    assert _jauge(vue, "Loisirs").longueur() == pytest.approx(1.0)


def test_etat_et_couleur_du_pourcentage(vue):
    ok, proche, depasse = (_jauge(vue, c) for c in
                           ("Alimentation", "Logement", "Loisirs"))
    assert (ok.etat, proche.etat, depasse.etat) == ("ok", "proche", "depasse")
    # Dépassé : en rouge et en gras ; on le voit sans regarder la barre.
    assert T["debit"] in depasse.etiquette.styleSheet()
    assert "font-weight: 600" in depasse.etiquette.styleSheet()
    assert T["avertissement"] in proche.etiquette.styleSheet()
    assert T["moderne_titre"] in ok.etiquette.styleSheet()
    assert T["moderne_jauge_depasse"] in depasse.plein.styleSheet()
    assert T["moderne_jauge_ok"] in ok.plein.styleSheet()


def test_sans_budget_un_tiret_et_pas_de_barre(vue):
    j = _jauge(vue, "Santé")
    assert j.texte() == "—"
    assert j.etat == "sans_budget"
    assert not j.piste.isVisibleTo(j)


def test_lignes_plus_hautes(vue):
    assert vue.table.verticalHeader().defaultSectionSize() >= 34


def test_le_tri_garde_une_jauge_en_face_de_chaque_ligne(vue):
    vue.table.horizontalHeader().setSortIndicator(2, Qt.DescendingOrder)
    assert vue.model.item(0, 0).text() == "Alimentation"
    assert _jauge(vue, "Loisirs").texte() == "130\xa0%"
    assert _jauge(vue, "Alimentation").texte() == "75\xa0%"


def test_pourcentage_lisible_sur_la_ligne_choisie(vue, qapp):
    """Défaut vu sur l'aperçu : « 130 % » rouge illisible sur le bleu de la
    ligne choisie. Il passe dans la couleur du texte sélectionné, puis
    reprend sa couleur quand la ligne n'est plus choisie."""
    j = _jauge(vue, "Loisirs")
    vue.table.selectRow(_ligne(vue, "Loisirs"))
    qapp.processEvents()
    assert T["texte_selection"] in j.etiquette.styleSheet()
    assert T["debit"] not in j.etiquette.styleSheet()
    # Le tiret d'une ligne sans budget aussi.
    sante = _jauge(vue, "Santé")
    vue.table.selectRow(_ligne(vue, "Santé"))
    qapp.processEvents()
    assert T["texte_selection"] in sante.etiquette.styleSheet()
    assert T["debit"] in j.etiquette.styleSheet()


# ── Couleurs des jauges, en clair et en sombre ──────────────────────────
def _luminance(hexa: str) -> float:
    def canal(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hexa[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * canal(r) + 0.7152 * canal(g) + 0.0722 * canal(b)


def _contraste(a: str, b: str) -> float:
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


@pytest.mark.parametrize("p", [CLAIR, SOMBRE], ids=["clair", "sombre"])
def test_pourcentage_lisible_sur_la_carte_et_les_lignes_alternees(p):
    for encre in ("moderne_titre", "avertissement", "debit"):
        for fond in ("moderne_carte", "moderne_fond"):
            assert _contraste(p[encre], p[fond]) >= 4.5, (encre, fond)


@pytest.mark.parametrize("p", [CLAIR, SOMBRE], ids=["clair", "sombre"])
def test_barre_depassee_se_detache_de_sa_piste(p):
    # La rouge doit se voir (3 pour 1). En clair, la verte et l'orange
    # restent sous ce seuil (couleurs de l'écran d'avant) : le pourcentage
    # écrit à côté porte l'information. En sombre, toutes le passent.
    noms = (("moderne_jauge_ok", "moderne_jauge_proche",
             "moderne_jauge_depasse") if p is SOMBRE
            else ("moderne_jauge_depasse",))
    for nom in noms:
        assert _contraste(p[nom], p["moderne_piste"]) >= 3.0, nom


def test_en_sombre_les_jauges_prennent_les_couleurs_du_sombre(qapp, tmp_path):
    from comptesbudget.ui.views.budget import JaugeBudget
    theme.choisir_theme("sombre")
    try:
        j = JaugeBudget(130.0, 100.0)
        assert SOMBRE["moderne_jauge_depasse"] in j.plein.styleSheet()
        assert SOMBRE["debit"] in j.etiquette.styleSheet()
    finally:
        theme.choisir_theme("clair")
