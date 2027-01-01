"""Dessine l'icône et le logo de Pécule : un sac noué et un jeton €.

Pourquoi ce script : l'icône précédente venait d'une banque d'icônes dont la
licence n'était pas connue. Celle-ci est tracée ici, en formes géométriques :
aucune image, aucune police ni aucune icône d'un tiers. Le symbole € est lui
aussi dessiné (un arc et deux barres). Elle est donc sous la même licence MIT
que le reste du projet.

Écrit deux fichiers :
  * Budget.ico           : sept tailles, de 16 à 256 pixels ;
  * docs/media/logo.png  : le logo du site, 256 pixels.

Jusqu'à 32 pixels, un dessin simplifié prend le relais : jeton plus grand,
symbole € plus épais, sans reflet ni liseré. Sinon le € devient une tache.

Lancement (depuis n'importe où) :

    py outils/dessiner_icone.py              → écrase Budget.ico et logo.png
    py outils/dessiner_icone.py mon_dossier  → écrit ailleurs, pour voir

Relancer ensuite outils/couverture.py, dont les images portent le logo.
"""
import math
import os
import struct
import sys

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QRectF, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TAILLES = (16, 24, 32, 48, 64, 128, 256)
# Jusqu'à cette taille comprise, le dessin simplifié.
PETITE_TAILLE = 32

BLEU, BLEU_CLAIR, BLEU_NUIT = "#2F6FDE", "#5C93F0", "#17356F"
OR, OR_FONCE = "#F7C548", "#DD9C1C"


def euro(cx: float, cy: float, r: float, epaisseur: float) -> str:
    """Le symbole € : un arc ouvert à droite et deux barres."""
    angle = math.radians(48)
    x, h = cx + r * math.cos(angle), r * math.sin(angle)
    gauche = cx - r * 1.5
    return (
        f'<g fill="none" stroke="{BLEU_NUIT}" stroke-width="{epaisseur}" '
        f'stroke-linecap="round">'
        f'<path d="M{x:.1f} {cy - h:.1f} A{r} {r} 0 1 0 {x:.1f} {cy + h:.1f}"/>'
        f'<path stroke-linecap="butt" stroke-width="{epaisseur * .8:.1f}" '
        f'd="M{gauche:.1f} {cy - r * .33:.1f} H{cx + r * .25:.1f} '
        f'M{gauche:.1f} {cy + r * .33:.1f} H{cx + r * .1:.1f}"/></g>')


def dessin(petit: bool = False) -> str:
    """Le dessin complet, en SVG, sur une feuille de 256 x 256."""
    corps = (f'<path fill="{BLEU}" d="M100 88 C58 114 22 158 22 202 '
             f'C22 234 44 246 78 246 H178 C212 246 234 234 234 202 '
             f'C234 158 198 114 156 88 Z"/>')
    col = (f'<path fill="{BLEU_CLAIR}" d="M102 78 L78 32 C73 20 86 9 98 16 '
           f'C108 22 114 22 128 12 C142 22 148 22 158 16 '
           f'C170 9 183 20 178 32 L154 78 Z"/>')
    lien = (f'<rect x="84" y="70" width="88" height="24" rx="12" '
            f'fill="{BLEU_NUIT}"/>')
    if petit:
        cx, cy, r = 166, 166, 80
        details, symbole = "", euro(cx + 10, cy, 46, 17)
    else:
        cx, cy, r = 182, 182, 62
        # Le reflet du sac et le liseré du jeton.
        details = (
            f'<path d="M50 196 C51 172 64 150 82 134" fill="none" '
            f'stroke="{BLEU_CLAIR}" stroke-width="12" stroke-linecap="round"/>')
        symbole = (f'<circle cx="{cx}" cy="{cy}" r="{r - 8}" fill="none" '
                   f'stroke="{OR_FONCE}" stroke-width="5"/>'
                   + euro(cx + 7, cy, 31, 11))
    jeton = (f'<circle cx="{cx}" cy="{cy}" r="{r + 8}" fill="{BLEU_NUIT}"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{OR}"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">'
            + corps + col + lien + details + jeton + symbole + '</svg>')


def rendre(taille: int) -> QImage:
    """L'icône en image carrée, sur fond transparent."""
    image = QImage(taille, taille, QImage.Format_ARGB32_Premultiplied)
    image.fill(Qt.transparent)
    p = QPainter(image)
    p.setRenderHint(QPainter.Antialiasing)
    source = dessin(taille <= PETITE_TAILLE).encode("utf-8")
    QSvgRenderer(QByteArray(source)).render(p, QRectF(0, 0, taille, taille))
    p.end()
    return image.convertToFormat(QImage.Format_ARGB32)


def en_png(image: QImage) -> bytes:
    tampon = QByteArray()
    flux = QBuffer(tampon)
    flux.open(QIODevice.WriteOnly)
    image.save(flux, "PNG")
    return bytes(tampon.data())


def ecrire_ico(chemin: str, pngs: list[tuple[int, bytes]]):
    """Écrit un .ico dont chaque taille est un PNG (Windows Vista et après)."""
    entete = struct.pack("<HHH", 0, 1, len(pngs))
    repertoire, donnees = b"", b""
    debut = 6 + 16 * len(pngs)
    for cote, png in pngs:
        c = 0 if cote >= 256 else cote        # 0 veut dire 256 dans un .ico
        repertoire += struct.pack("<BBBBHHII", c, c, 0, 0, 1, 32, len(png),
                                  debut + len(donnees))
        donnees += png
    with open(chemin, "wb") as f:
        f.write(entete + repertoire + donnees)


def main():
    app = QApplication.instance() or QApplication([])   # noqa: F841
    if len(sys.argv) > 1:
        os.makedirs(sys.argv[1], exist_ok=True)
        ico = os.path.join(sys.argv[1], "Budget.ico")
        logo = os.path.join(sys.argv[1], "logo.png")
    else:
        ico = os.path.join(RACINE, "Budget.ico")
        logo = os.path.join(RACINE, "docs", "media", "logo.png")
    ecrire_ico(ico, [(t, en_png(rendre(t))) for t in TAILLES])
    if not rendre(256).save(logo):
        raise SystemExit(f"Écriture impossible : {logo}")
    print(f"Écrits : {ico}\n         {logo}")


if __name__ == "__main__":
    main()
