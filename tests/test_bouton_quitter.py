"""Bouton « Quitter » et raccourci Ctrl+Q (13/11/2026).

Demande d'un utilisateur : un bouton « Quitter », plus parlant que la croix
de la fenêtre. Il est petit, sur la ligne du numéro de version, en bas du
menu de gauche : un bouton de plus à la taille des autres aurait fait
déborder le menu sur un portable 1366 × 768 (choix de l'auteur).
"""

from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QPushButton, QScrollArea

from comptesbudget.constants import APP_VERSION
from comptesbudget.database import Database


def _fenetre(tmp_path):
    from comptesbudget.ui.main_window import MainWindow

    db = Database(str(tmp_path / "quitter.db"))
    db.set_setting("initial_balance", "0")
    return MainWindow(db)


def _bouton_quitter(fenetre):
    menu = fenetre.centralWidget().findChild(QScrollArea).widget()
    boutons = [b for b in menu.findChildren(QPushButton)
               if "Quitter" in b.text()]
    assert len(boutons) == 1, [b.text() for b in menu.findChildren(QPushButton)]
    return boutons[0]


def test_bouton_quitter_dans_le_menu_et_ferme_la_fenetre(qapp, tmp_path, monkeypatch):
    fenetre = _fenetre(tmp_path)
    appels = []
    monkeypatch.setattr(fenetre, "close", lambda: appels.append(1) or True)
    _bouton_quitter(fenetre).click()
    assert appels == [1]


def test_bouton_quitter_sur_la_ligne_de_la_version(qapp, tmp_path):
    from PySide6.QtWidgets import QLabel

    fenetre = _fenetre(tmp_path)
    bouton = _bouton_quitter(fenetre)
    version = [l for l in bouton.parentWidget().findChildren(QLabel)
               if l.text() == f"v{APP_VERSION}"]
    assert version, "le numéro de version doit être à côté du bouton"
    assert version[0].parentWidget() is bouton.parentWidget()


def test_raccourci_ctrl_q(qapp, tmp_path, monkeypatch):
    fenetre = _fenetre(tmp_path)
    raccourcis = [s for s in fenetre.findChildren(QShortcut)
                  if s.key() == QKeySequence("Ctrl+Q")]
    assert len(raccourcis) == 1
    appels = []
    monkeypatch.setattr(fenetre, "close", lambda: appels.append(1) or True)
    raccourcis[0].activated.emit()
    assert appels == [1]


def test_le_menu_ne_grandit_pas(qapp, tmp_path):
    """Les petits boutons du pied (« À propos », « Quitter ») restent sur la
    ligne de la version : ils ne font pas grandir le menu d'un vrai bouton.

    19-11-2026 (relevé sous Linux) : la limite fixe de 654 px dépendait des
    polices. On compare donc le menu avec et sans eux, en proportion d'un
    bouton normal, quelles que soient les polices."""
    fenetre = _fenetre(tmp_path)
    fenetre.show()
    qapp.processEvents()
    menu = fenetre.centralWidget().findChild(QScrollArea).widget()
    normal = [b for b in menu.findChildren(QPushButton)
              if b not in (fenetre.btn_a_propos, fenetre.btn_quitter)][0]
    hauteur_bouton = normal.sizeHint().height()
    avec = menu.sizeHint().height()
    fenetre.btn_a_propos.hide()
    fenetre.btn_quitter.hide()
    qapp.processEvents()
    sans = menu.sizeHint().height()
    fenetre.close()
    assert avec - sans < hauteur_bouton / 2, (
        f"menu : {avec} px avec les boutons, {sans} px sans "
        f"(bouton normal : {hauteur_bouton} px)")
