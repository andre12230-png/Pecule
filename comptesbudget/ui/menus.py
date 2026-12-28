"""Garder les menus entiers à l'écran (barre des tâches comprise).

Qt place les menus et les listes déroulantes d'après l'écran ENTIER : près du
bas d'une fenêtre agrandie, les dernières entrées passaient sous la barre des
tâches (vu le 28-12-2026). Un seul filtre, posé sur l'application, vaut pour
tous : clic droit, boutons du bandeau, champs de saisie, listes déroulantes.
"""

from PySide6.QtCore import QEvent, QObject, QPoint
from PySide6.QtWidgets import QApplication, QMenu, QWidget


def zone_utile(menu):
    """La partie de l'écran non couverte par la barre des tâches."""
    ecran = QApplication.screenAt(menu.pos()) or menu.screen()
    return ecran.availableGeometry()


def _est_un_menu(objet) -> bool:
    """Un menu, ou la fenêtre d'une liste déroulante (que Qt ne montre pas
    comme un menu : on la reconnaît à son nom de classe)."""
    if isinstance(objet, QMenu):
        return True
    return (isinstance(objet, QWidget)
            and objet.metaObject().className() == "QComboBoxPrivateContainer")


class _MenusSurLEcran(QObject):
    """Au moment où un menu s'affiche, le remonte (ou le décale vers la
    gauche) s'il déborde de la zone utile. Un menu qui tient ne bouge pas."""

    def eventFilter(self, objet, evenement):
        if evenement.type() == QEvent.Show and _est_un_menu(objet):
            zone = zone_utile(objet)
            x = min(objet.x(), zone.right() - objet.width() + 1)
            y = min(objet.y(), zone.bottom() - objet.height() + 1)
            # Menu plus grand que la zone : on garde au moins son début.
            voulu = QPoint(max(x, zone.left()), max(y, zone.top()))
            if voulu != objet.pos():
                objet.move(voulu)
        return False


def garder_les_menus_a_l_ecran(app):
    """Pose le filtre sur l'application et le renvoie."""
    filtre = _MenusSurLEcran(app)
    app.installEventFilter(filtre)
    return filtre
