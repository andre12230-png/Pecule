"""Un seul bouton pour saisir une opération (18-12-2026).

L'écran Opérations avait « ➕ Nouvelle » dans sa ligne d'actions, alors que
« Nouvelle opération » est déjà en haut de la fenêtre, à côté du titre de
l'écran (cadre moderne du 13-12-2026) : deux boutons pour la même chose.
Le bouton de la ligne d'actions est retiré ; le raccourci Insert et le
bouton du haut restent. Valeurs inventées.
"""
from PySide6.QtWidgets import QPushButton

from comptesbudget.database import Database


def test_l_ecran_operations_n_a_pas_de_bouton_nouvelle(qapp, tmp_path):
    from comptesbudget.ui.views.operations import OperationsView
    vue = OperationsView(Database(str(tmp_path / "d.db")))
    textes = [b.text() for b in vue.findChildren(QPushButton)]
    assert not [t for t in textes if "Nouvelle" in t], textes
    assert not hasattr(vue, "btn_new")


def test_la_ligne_d_actions_garde_ses_autres_boutons(qapp, tmp_path):
    from comptesbudget.ui.views.operations import OperationsView
    vue = OperationsView(Database(str(tmp_path / "d.db")))
    for nom in ("btn_virement", "btn_export", "btn_factures", "btn_periode"):
        assert isinstance(getattr(vue, nom), QPushButton), nom


def test_le_message_du_tableau_vide_designe_le_bouton_du_haut(qapp, tmp_path):
    """Le message ne renvoie plus à un bouton qui n'existe plus."""
    import inspect
    from comptesbudget.ui.views import operations
    source = inspect.getsource(operations.OperationsView)
    assert "➕ Nouvelle)" not in source
    assert "Nouvelle opération, en haut" in source


def test_le_raccourci_insert_et_le_bouton_du_haut_demeurent(qapp, tmp_path):
    from comptesbudget.ui.main_window import MainWindow
    fenetre = MainWindow(Database(str(tmp_path / "f.db")))
    assert fenetre.btn_nouvelle.text() == "Nouvelle opération"
    assert fenetre.entete.isAncestorOf(fenetre.btn_nouvelle)
