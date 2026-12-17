"""La barre de défilement (« ascenseur ») se voit, en clair comme en sombre.

Signalé le 17-12-2026 : en mode sombre, la poignée de l'ascenseur ne se
voyait pratiquement pas. Fusion la peignait de la couleur des cartes, un peu
plus foncée que sa gouttière (1,09 pour 1 ; 1,11 en clair). La charte veut
3 pour 1 pour ce qu'on clique, sur la page comme sur une carte : la poignée
se pose sur l'une ou l'autre (pages, tableaux, listes).

Le test mesure la couleur réellement peinte au cœur de la poignée.
Écrit avant la correction et vu en échec.
"""
import pytest
from PySide6.QtCore import QPoint, Qt
from PySide6.QtWidgets import (QLabel, QScrollArea, QStyle, QStyleOptionSlider,
                               QVBoxLayout, QWidget)

from comptesbudget import theme
from comptesbudget.theme import T


def _luminance(couleur) -> float:
    def canal(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return (0.2126 * canal(couleur.red()) + 0.7152 * canal(couleur.green())
            + 0.0722 * canal(couleur.blue()))


def _contraste(a, b) -> float:
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _couleur_de_la_poignee(qapp):
    """Une page qui défile, comme le Bilan : la couleur peinte au cœur de la
    poignée de son ascenseur vertical."""
    from PySide6.QtGui import QColor
    page = QWidget()
    page.setAttribute(Qt.WA_DontShowOnScreen)
    page.setAutoFillBackground(True)
    disposition = QVBoxLayout(page)
    zone = QScrollArea()
    contenu = QWidget()
    lignes = QVBoxLayout(contenu)
    for i in range(80):
        lignes.addWidget(QLabel(f"ligne {i}"))
    zone.setWidget(contenu)
    disposition.addWidget(zone)
    page.resize(300, 400)
    page.show()
    for _ in range(3):
        qapp.processEvents()
    barre = zone.verticalScrollBar()
    assert barre.isVisible() and barre.maximum() > 0
    option = QStyleOptionSlider()
    barre.initStyleOption(option)
    poignee = barre.style().subControlRect(
        QStyle.CC_ScrollBar, option, QStyle.SC_ScrollBarSlider, barre)
    centre = barre.mapTo(page, poignee.center())
    couleur = QColor(page.grab().toImage().pixelColor(centre))
    _detruire(page)
    return couleur


def _detruire(fenetre):
    """Détruire, pas seulement fermer (charte, section 7) : une fenêtre
    laissée en vie gardait l'activation, et les tests de frappe suivants
    (test_categorie_garde_la_casse) ne recevaient plus le clavier."""
    from PySide6.QtCore import QCoreApplication, QEvent
    fenetre.close()
    fenetre.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)


@pytest.mark.parametrize("nom", ["clair", "sombre"])
def test_la_poignee_de_l_ascenseur_se_voit(qapp, nom):
    from PySide6.QtGui import QColor
    from comptesbudget.app import appliquer_theme
    theme.choisir_theme(nom)
    appliquer_theme(qapp)
    couleur = _couleur_de_la_poignee(qapp)
    for cle in ("moderne_fond", "moderne_carte"):
        rapport = _contraste(couleur, QColor(T[cle]))
        assert rapport >= 3, (
            f"{nom} : poignée {couleur.name()} sur {cle} {T[cle]} : "
            f"{rapport:.2f} pour 1 (3 exigés)")


def test_l_ascenseur_garde_sa_largeur(qapp):
    """La barre garde les 14 px de Fusion : rien ne se décale dans les
    pages ni dans le bandeau de gauche, qui s'élargit de sa largeur."""
    from comptesbudget.app import appliquer_theme
    theme.choisir_theme("sombre")
    appliquer_theme(qapp)
    zone = QScrollArea()
    assert zone.verticalScrollBar().sizeHint().width() == 14
    _detruire(zone)
