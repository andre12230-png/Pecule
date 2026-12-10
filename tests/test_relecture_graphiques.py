"""Graphiques du Bilan (relecture de design du 30/09/2026).

Écrits avant la correction et vus en échec.
"""
from datetime import date, timedelta

import pytest

from comptesbudget.database import Database


@pytest.mark.parametrize("bas, haut, attendu", [
    (0, 2618, [0, 1000, 2000, 3000]),
    (2000, 12000, [2000, 4000, 6000, 8000, 10000, 12000]),
    (-350, 900, [-500, 0, 500, 1000]),
    (0, 100, [0, 20, 40, 60, 80, 100]),
])
def test_graduations_rondes(bas, haut, attendu):
    """L'axe des montants tombait sur 654, 1309, 1963, 2618."""
    from comptesbudget.ui.views.bilan import graduations_euros
    valeurs = [v for v, _t in graduations_euros(bas, haut)]
    assert valeurs == attendu


def test_graduations_en_euros_milliers_separes():
    from comptesbudget.ui.views.bilan import graduations_euros
    assert graduations_euros(0, 100)[0][1] == "0\xa0€"
    textes = [t for _v, t in graduations_euros(2000, 12000)]
    assert "12\xa0000\xa0€" in textes


def _tx(**kw):
    base = {"id": "x", "date": "2026-06-01", "date_valeur": "2026-06-01",
            "libelle": "OP", "libelle_op": "OP", "reference": "", "type": "",
            "categorie": "Non classé", "sous_cat": "", "info": "",
            "montant": -10.0, "pointee": 1}
    base.update(kw)
    return base


@pytest.fixture
def bilan(qapp, tmp_path):
    from comptesbudget.ui.views.bilan import BilanView
    d = Database(str(tmp_path / "graphiques.db"))
    d.set_setting("initial_balance", "1000")
    d.set_setting("initial_date", "2020-01-01")
    jour = date.today().replace(day=1)
    cats = ["Alimentation", "Transports", "Loisirs", "Santé", "Shopping",
            "Abonnements", "Famille", "Impôts et taxes", "Cadeaux et dons"]
    for i in range(12):
        j = (jour - timedelta(days=31 * i)).replace(day=2).isoformat()
        d.insert_tx(_tx(id=f"r{i}", date=j, date_valeur=j, categorie="Revenus",
                        montant=2618.0))
        for k, c in enumerate(cats):
            d.insert_tx(_tx(id=f"d{i}-{k}", date=j, date_valeur=j, categorie=c,
                            montant=-(50.0 + 10 * k)))
    vue = BilanView(d)
    vue.period = jour.strftime("%Y-%m")
    vue.refresh()
    return vue


def test_axes_des_montants_en_euros(bilan):
    from PySide6.QtCharts import QCategoryAxis
    from PySide6.QtCore import Qt
    for graphique in (bilan.bar_chart, bilan.solde_chart):
        axes = graphique.axes(Qt.Vertical)
        assert axes and isinstance(axes[0], QCategoryAxis), graphique
        assert all(t.endswith("\xa0€") for t in axes[0].categoriesLabels())
        # Qt remplaçait les étiquettes par « … » dès que le graphique
        # manquait un peu de hauteur.
        assert not axes[0].truncateLabels()


def test_repartition_reunit_le_reste_dans_autres(bilan):
    """Neuf catégories : huit lignes au plus, les deux plus petites réunies
    dans « Autres », sans rien perdre du total (essai moderne, 10-12-2026 :
    barres horizontales à la place du camembert)."""
    donnees = bilan.repartition.donnees
    assert len(donnees) == 8
    assert donnees[-1][0] == "Autres"
    montants = [m for _c, m in donnees[:-1]]
    assert montants == sorted(montants, reverse=True)


def test_mois_de_l_axe_en_8_points(bilan):
    """Les mois se coupaient (« N… », « A… ») ; charte : jamais sous 8 pt."""
    from PySide6.QtCore import Qt
    axe_x = bilan.bar_chart.axes(Qt.Horizontal)[0]
    assert axe_x.labelsFont().pointSize() == 8


def test_courbe_du_solde_ecrit_toutes_ses_graduations(bilan, qapp):
    """Audit de design du 04/10/2026 : dans une fenêtre ordinaire, la zone de
    tracé de la courbe du solde ne faisait que 70 px de haut. Qt n'y logeait
    pas six étiquettes et en sautait une sur deux : l'axe se lisait
    « 2 000 / 6 000 / 10 000 € », un pas de 4 000 contraire à la charte.
    Chaque graduation doit disposer d'au moins une hauteur de texte."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QFontMetrics
    bilan.setAttribute(Qt.WA_DontShowOnScreen, True)
    bilan.resize(1100, 700)
    bilan.show()
    for _ in range(5):
        qapp.processEvents()
    axe = bilan.solde_chart.axes(Qt.Vertical)[0]
    n = len(axe.categoriesLabels())
    assert n >= 3
    par_graduation = bilan.solde_chart.plotArea().height() / (n - 1)
    assert par_graduation >= QFontMetrics(axe.labelsFont()).height() * 1.5
