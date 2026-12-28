"""Un menu ne doit pas passer sous la barre des tâches (vu le 28-12-2026 :
fenêtre agrandie, clic droit sur une ligne du bas, la dernière entrée était
cachée). Qt place les menus d'après l'écran entier, barre comprise."""

import inspect

import pytest
from PySide6.QtCore import QEvent, QPoint, QRect
from PySide6.QtWidgets import QComboBox, QMenu, QWidget

from comptesbudget import app as application
from comptesbudget.ui import menus

# Hauteur de la « barre des tâches » simulée en bas de l'écran (et une barre
# verticale à droite) : le résultat ne dépend pas du PC qui lance les tests.
BARRE = 150


@pytest.fixture
def zone(qapp, monkeypatch):
    ecran = qapp.primaryScreen().geometry()
    utile = QRect(ecran.left(), ecran.top(),
                  ecran.width() - BARRE, ecran.height() - BARRE)
    monkeypatch.setattr(menus, "zone_utile", lambda menu: utile)
    filtre = menus.garder_les_menus_a_l_ecran(qapp)
    yield utile
    qapp.removeEventFilter(filtre)


def _ouvrir(qapp, point, n=6):
    m = QMenu()
    for i in range(n):
        m.addAction(f"Action {i}")
    m.popup(point)
    qapp.processEvents()
    return m


def test_le_menu_reste_au_dessus_de_la_barre_des_taches(qapp, zone):
    m = _ouvrir(qapp, QPoint(zone.left() + 50, zone.bottom() - 30))
    assert m.geometry().bottom() <= zone.bottom()
    m.close()


def test_le_menu_reste_a_gauche_d_une_barre_verticale(qapp, zone):
    m = _ouvrir(qapp, QPoint(zone.right() - 20, zone.top() + 50))
    assert m.geometry().right() <= zone.right()
    m.close()


def test_un_menu_qui_tient_ne_bouge_pas(qapp, zone):
    m = _ouvrir(qapp, QPoint(zone.left() + 50, zone.top() + 40))
    assert m.pos() == QPoint(zone.left() + 50, zone.top() + 40)
    m.close()


def _ouvrir_une_liste(qapp, zone, au_dessus_du_bas, choix, saisie=False):
    """Une liste déroulante posée à `au_dessus_du_bas` points du bas de la
    zone utile, ouverte. Renvoie la fenêtre et la liste."""
    fenetre = QWidget()
    fenetre.setGeometry(zone.left(), zone.top(), 400, zone.height())
    case = QComboBox(fenetre)
    case.setEditable(saisie)
    case.addItems([f"Choix {i}" for i in range(choix)])
    case.move(20, zone.height() - au_dessus_du_bas)
    fenetre.show()
    qapp.processEvents()
    case.showPopup()
    qapp.processEvents()
    return fenetre, case


@pytest.mark.parametrize("au_dessus_du_bas, choix, saisie", [
    (40, 3, False), (40, 25, False), (120, 10, False), (40, 3, True)])
def test_la_liste_deroulante_reste_au_dessus_de_la_barre(
        qapp, zone, au_dessus_du_bas, choix, saisie):
    fenetre, case = _ouvrir_une_liste(qapp, zone, au_dessus_du_bas, choix,
                                      saisie)
    assert case.view().window().geometry().bottom() <= zone.bottom()
    case.hidePopup()
    fenetre.close()


def test_le_filtre_laisse_passer_les_evenements(qapp, zone):
    filtre = menus.garder_les_menus_a_l_ecran(qapp)
    m = QMenu()
    assert filtre.eventFilter(m, QEvent(QEvent.Show)) is False
    qapp.removeEventFilter(filtre)


def test_le_programme_pose_la_protection(qapp):
    assert "garder_les_menus_a_l_ecran(app)" in inspect.getsource(application.main)
