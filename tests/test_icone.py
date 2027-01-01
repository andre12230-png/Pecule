"""L'icône de Pécule est bien celle que dessine outils/dessiner_icone.py.

Elle doit rester un dessin du projet, sous sa licence : une image venue
d'ailleurs, remise par erreur, ferait échouer ces tests."""
import os
import struct
import sys

import pytest
from PySide6.QtGui import QImage

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "outils"))

import dessiner_icone  # noqa: E402


def images_de_l_icone():
    """Taille → image, pour chaque image contenue dans Budget.ico."""
    with open(os.path.join(RACINE, "Budget.ico"), "rb") as f:
        contenu = f.read()
    images = {}
    for k in range(struct.unpack("<H", contenu[4:6])[0]):
        *_, taille, debut = struct.unpack(
            "<BBBBHHII", contenu[6 + 16 * k:22 + 16 * k])
        image = QImage.fromData(contenu[debut:debut + taille])
        images[image.width()] = image
    return images


def ecart_moyen(a, b):
    """Écart moyen par pixel (0 à 255), opacité comprise. Un léger écart est
    admis : le lissage des bords peut changer d'une version de Qt à l'autre."""
    assert (a.width(), a.height()) == (b.width(), b.height())
    total = 0
    for y in range(a.height()):
        for x in range(a.width()):
            c, d = a.pixelColor(x, y), b.pixelColor(x, y)
            total += abs(c.alpha() - d.alpha())
            if c.alpha() and d.alpha():
                total += (abs(c.red() - d.red()) + abs(c.green() - d.green())
                          + abs(c.blue() - d.blue())) / 3
    return total / (a.width() * a.height())


def test_l_icone_contient_toutes_les_tailles(qapp):
    assert sorted(images_de_l_icone()) == sorted(dessiner_icone.TAILLES)


@pytest.mark.parametrize("taille", dessiner_icone.TAILLES)
def test_l_icone_est_le_dessin_du_projet(qapp, taille):
    image = images_de_l_icone()[taille]
    assert ecart_moyen(image, dessiner_icone.rendre(taille)) < 2
    assert image.pixelColor(0, 0).alpha() == 0, "le fond doit être transparent"


def test_le_logo_du_site_est_le_meme_dessin(qapp):
    logo = QImage(os.path.join(RACINE, "docs", "media", "logo.png"))
    assert ecart_moyen(logo, dessiner_icone.rendre(256)) < 2
