"""Icônes Lucide du cadre de la fenêtre (essai de design moderne).

Décision de l'auteur du 12-12-2026 : les icônes Lucide (lucide.dev, licence
ISC, compatible avec la MIT de Pécule) remplacent les émojis du cadre.
Seules les icônes qui servent sont livrées, dans le dossier « icones » à la
racine du projet, avec leur licence (LICENCE-Lucide.txt). Les deux scripts
de construction l'embarquent (--add-data) : sans lui, l'exe afficherait des
boutons sans icône.

Chaque icône est un petit dessin SVG en traits dont la couleur s'appelle
« currentColor » : on la remplace par la couleur voulue avant de dessiner,
pour suivre le thème (clair ou sombre). Le dessin est fait ici, par le
module SVG de Qt, en images nettes à l'échelle 1 et 2 (écrans à forte
densité).
"""

from pathlib import Path
from typing import Optional

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from ..constants import fichier_livre
from ..theme import T

# Les icônes livrées : le test vérifie que chacune est là, et rien qu'un dessin.
NOMS = (
    # Les cinq écrans
    "house", "list", "target", "tag", "calendar-clock",
    # Outils et réglages
    "search", "printer", "database", "wand-sparkles", "landmark",
    "settings", "circle-question-mark",
    # En-tête et bandeau
    "file-down", "plus", "chart-column", "log-out",
)


def _dessin(svg: str, taille: int, echelle: int) -> QPixmap:
    """Le SVG dessiné dans une image carrée transparente."""
    rendu = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    image = QPixmap(taille * echelle, taille * echelle)
    image.fill(Qt.transparent)
    if rendu.isValid():
        peintre = QPainter(image)
        peintre.setRenderHint(QPainter.Antialiasing, True)
        rendu.render(peintre, QRectF(0, 0, taille * echelle, taille * echelle))
        peintre.end()
    image.setDevicePixelRatio(echelle)
    return image


def icone(nom: str, couleur: Optional[str] = None, taille: int = 18,
          couleur_choisie: Optional[str] = None) -> QIcon:
    """L'icône `nom` dans la couleur voulue (gris discret du thème par
    défaut). `couleur_choisie` : sa couleur quand le bouton est enfoncé
    (l'écran ouvert, dans le bandeau). Icône vide si le fichier manque :
    le bouton garde alors son texte, rien ne plante."""
    chemin = fichier_livre(str(Path("icones") / f"{nom}.svg"))
    if not chemin:
        return QIcon()
    source = Path(chemin).read_text(encoding="utf-8")
    resultat = QIcon()
    etats = [(couleur or T["moderne_discret"], QIcon.Off)]
    if couleur_choisie:
        etats.append((couleur_choisie, QIcon.On))
    for teinte, etat in etats:
        svg = source.replace("currentColor", teinte)
        for echelle in (1, 2):
            resultat.addPixmap(_dessin(svg, taille, echelle), QIcon.Normal, etat)
    return resultat
