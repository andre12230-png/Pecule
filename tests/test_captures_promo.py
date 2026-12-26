"""Le script des captures de la vitrine suit l'interface.

Il n'est lancé qu'avant une sortie : resté sur les anciens onglets après la
nouvelle allure, il s'arrêtait en erreur sans que rien ne le signale."""

import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "outils"))


def test_les_quatre_captures_sont_produites(qapp, tmp_path, monkeypatch):
    import captures_promo
    from comptesbudget.ui.main_window import MainWindow

    # Le script neutralise l'invite de premier lancement : on la rend ensuite.
    monkeypatch.setattr(MainWindow, "_premier_lancement",
                        MainWindow._premier_lancement)
    # Pas d'attente de dessin : seule la marche du script est essayée.
    monkeypatch.setattr(captures_promo, "_laisser_dessiner",
                        lambda app, secondes: app.processEvents())

    db = captures_promo.construire_base(str(tmp_path / "demo.db"))
    captures_promo.photographier(db, str(tmp_path / "captures"))

    assert sorted(os.listdir(tmp_path / "captures")) == [
        "promo_1_bilan.png", "promo_2_operations.png",
        "promo_3_budget.png", "promo_4_previsionnel.png"]


def test_les_captures_ignorent_les_preferences_du_pc(qapp, tmp_path, monkeypatch):
    """La capture des Opérations sortait triée par libellé (26/12/2026) : le
    script reprenait le tri choisi par la personne qui le lance."""
    import captures_promo
    from PySide6.QtCore import Qt
    from comptesbudget import theme
    from comptesbudget.ui.main_window import MainWindow
    from comptesbudget.ui.models import COL_LIBELLE, TxTableModel
    from comptesbudget.ui.views import operations

    monkeypatch.setattr(MainWindow, "_premier_lancement",
                        MainWindow._premier_lancement)
    monkeypatch.setattr(captures_promo, "_laisser_dessiner",
                        lambda app, secondes: app.processEvents())
    operations.enregistrer_tri(COL_LIBELLE, Qt.AscendingOrder)
    du_pc = theme.preferences
    lus, lire = [], operations.lire_tri
    monkeypatch.setattr(operations, "lire_tri",
                        lambda n: lus.append(lire(n)) or lus[-1])

    db = captures_promo.construire_base(str(tmp_path / "demo.db"))
    captures_promo.photographier(db, str(tmp_path / "captures"))

    assert lus == [(TxTableModel.COL_DATE_VALEUR, Qt.DescendingOrder)]
    # Les préférences du PC sont rendues, et n'ont pas été modifiées.
    assert theme.preferences is du_pc
    assert lire(9) == (COL_LIBELLE, Qt.AscendingOrder)
