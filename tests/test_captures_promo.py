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
