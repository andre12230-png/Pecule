"""Répartition des dépenses en barres (version moderne du Bilan).

Défaut vu le 10-12-2026 sur une copie de vraies données : la barre « Autres »
était grise, comme une catégorie dont la couleur est grise (« Crédits ») ;
en sombre, les deux se confondaient. « Autres » doit se reconnaître sans la
couleur, et dire ce qu'elle regroupe. Écrit avant la correction, vu en échec.
"""
from PySide6.QtWidgets import QFrame, QLabel


def _repartition(qapp, n):
    from comptesbudget.ui.views.bilan import RepartitionBarres
    r = RepartitionBarres()
    # n catégories inventées, de 100 € à 10 € (montants ronds).
    r.set_items({f"Catégorie {i}": 100.0 - i * 10 for i in range(n)})
    return r


def _bloc_autres(r):
    return next(b for b, cat in r._lignes if cat == r.AUTRES)


def test_autres_est_une_barre_creuse(qapp):
    r = _repartition(qapp, 10)
    barre = next(f for f in _bloc_autres(r).findChildren(QFrame)
                 if f.objectName() == "barreRepartition")
    style = barre.styleSheet()
    # Creuse : pas de fond plein, un contour. Aucune catégorie n'a cette allure.
    assert "background: transparent" in style
    assert "border:" in style


def test_autres_dit_combien_de_categories_il_regroupe(qapp):
    r = _repartition(qapp, 10)
    textes = [e.text() for e in _bloc_autres(r).findChildren(QLabel)]
    # 10 catégories, 8 lignes : 7 gardées, 3 réunies.
    assert "Autres (3 catégories)" in textes


def test_autres_liste_ses_categories_au_survol(qapp):
    r = _repartition(qapp, 10)
    bulle = _bloc_autres(r).toolTip()
    for i in (7, 8, 9):
        assert f"Catégorie {i}" in bulle
    assert "Catégorie 6" not in bulle


def test_sans_autres_toutes_les_barres_sont_pleines(qapp):
    r = _repartition(qapp, 8)
    assert all(cat != r.AUTRES for _b, cat in r._lignes)
    for barre in r.findChildren(QFrame, "barreRepartition"):
        assert "transparent" not in barre.styleSheet()
