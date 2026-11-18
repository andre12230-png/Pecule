"""Fenêtre « À propos de Pécule » (18/11/2026).

Ouverte par un clic sur le numéro de version, en bas du menu de gauche : un
lien discret, qui ne change ni la largeur ni la hauteur du menu.
"""

from PySide6.QtCore import QEvent, QPoint, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QLabel, QScrollArea

from comptesbudget import constants
from comptesbudget.database import Database


def _fenetre(tmp_path):
    from comptesbudget.ui.main_window import MainWindow

    db = Database(str(tmp_path / "apropos.db"))
    db.set_setting("initial_balance", "0")
    return MainWindow(db)


def _etiquette_version(fenetre):
    menu = fenetre.centralWidget().findChild(QScrollArea).widget()
    trouvees = [l for l in menu.findChildren(QLabel)
                if l.text() == f"v{constants.APP_VERSION}"]
    assert len(trouvees) == 1
    return trouvees[0]


def test_le_dialogue_donne_version_licence_et_depot(qapp):
    from comptesbudget.ui.a_propos import AProposDialog

    texte = AProposDialog().texte_complet()
    assert constants.APP_VERSION in texte
    assert "MIT" in texte
    assert "aucune garantie" in texte
    assert constants.DEPOT_URL in texte
    # Pécule ne se connecte à rien : la fenêtre le rappelle.
    assert "ne se connecte" in texte


def test_le_copyright_reprend_le_fichier_licence(qapp):
    """Une seule source : le nom affiché est celui du fichier LICENSE."""
    from pathlib import Path

    from comptesbudget.ui.a_propos import AProposDialog

    licence = (Path(__file__).resolve().parent.parent / "LICENSE").read_text(
        encoding="utf-8")
    ligne = next(l for l in licence.splitlines() if l.startswith("Copyright"))
    titulaire = ligne.replace("Copyright (c)", "").strip()   # « 2026 pseudo »
    assert titulaire in AProposDialog().texte_complet()


def test_clic_sur_la_version_ouvre_a_propos(qapp, tmp_path, monkeypatch):
    from comptesbudget.ui import a_propos

    ouvertures = []
    monkeypatch.setattr(a_propos.AProposDialog, "exec",
                        lambda self: ouvertures.append(self) or 0)
    fenetre = _fenetre(tmp_path)
    etiquette = _etiquette_version(fenetre)
    clic = QMouseEvent(QEvent.MouseButtonPress, QPoint(2, 2),
                       Qt.LeftButton, Qt.LeftButton, Qt.NoModifier)
    etiquette.mousePressEvent(clic)
    assert len(ouvertures) == 1


def test_la_version_annonce_son_role(qapp, tmp_path):
    etiquette = _etiquette_version(_fenetre(tmp_path))
    assert "propos" in etiquette.toolTip()
    assert etiquette.cursor().shape() == Qt.PointingHandCursor
