"""« À propos de Pécule » : version, licence, auteur, dépôt.

Ouverte par un clic sur le numéro de version, en bas du menu de gauche (lien
discret : le menu ne grandit pas). Rien n'est envoyé nulle part : le lien du
dépôt ne s'ouvre dans le navigateur que si l'utilisateur clique dessus.
"""

import os

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices, QIcon
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
)

from ..constants import APP_VERSION, COPYRIGHT_TITULAIRE, DEPOT_URL, _app_dir
from ..theme import T


class AProposDialog(QDialog):
    """Petite fenêtre d'information, sur le modèle de « Mise à jour »."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("À propos de Pécule")
        self.setMinimumWidth(420)
        v = QVBoxLayout(self)
        v.setSpacing(10)

        # Logo : l'icône de l'appli, si le fichier est là.
        ico = os.path.join(_app_dir(), "Budget.ico")
        if os.path.exists(ico):
            logo = QLabel()
            logo.setPixmap(QIcon(ico).pixmap(64, 64))
            logo.setAlignment(Qt.AlignCenter)
            v.addWidget(logo)

        titre = QLabel("<b style='font-size:16pt'>Pécule</b>")
        titre.setTextFormat(Qt.RichText)
        titre.setAlignment(Qt.AlignCenter)
        v.addWidget(titre)

        self.version = QLabel(f"Version {APP_VERSION}")
        self.version.setAlignment(Qt.AlignCenter)
        self.version.setStyleSheet(f"color:{T['texte_grise']}")
        v.addWidget(self.version)

        self.description = QLabel(
            "Pécule gère vos comptes et votre budget sur votre ordinateur.<br>"
            "Il est écrit en Python et bâti avec PySide6 (Qt).<br>"
            "Il ne se connecte à aucun serveur : vos données restent chez "
            "vous.")
        self.description.setTextFormat(Qt.RichText)
        self.description.setWordWrap(True)
        self.description.setAlignment(Qt.AlignCenter)
        v.addWidget(self.description)

        self.copyright = QLabel(f"<b>Copyright © {COPYRIGHT_TITULAIRE}</b>")
        self.copyright.setTextFormat(Qt.RichText)
        self.copyright.setAlignment(Qt.AlignCenter)
        v.addWidget(self.copyright)

        self.garantie = QLabel(
            "Ce logiciel est fourni sans aucune garantie, dans la mesure "
            "permise par la loi.")
        self.garantie.setWordWrap(True)
        self.garantie.setAlignment(Qt.AlignCenter)
        v.addWidget(self.garantie)

        self.licence = QLabel(
            f"Logiciel libre, sous licence MIT.<br>"
            f"<a href='{DEPOT_URL}'>{DEPOT_URL}</a>")
        self.licence.setTextFormat(Qt.RichText)
        self.licence.setAlignment(Qt.AlignCenter)
        # Le lien s'ouvre dans le navigateur, à la demande seulement.
        self.licence.setOpenExternalLinks(False)
        self.licence.linkActivated.connect(
            lambda adresse: QDesktopServices.openUrl(QUrl(adresse)))
        v.addWidget(self.licence)

        boutons = QHBoxLayout()
        boutons.addStretch()
        fermer = QPushButton("Fermer")
        fermer.setDefault(True)
        fermer.clicked.connect(self.accept)
        boutons.addWidget(fermer)
        boutons.addStretch()
        v.addLayout(boutons)

    def texte_complet(self) -> str:
        """Tout le texte affiché (sert aux tests)."""
        return "\n".join(
            e.text() for e in (self.version, self.description,
                               self.copyright, self.garantie, self.licence))
