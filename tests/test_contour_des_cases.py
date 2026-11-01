"""Le contour des cases à cocher reste entier en taille Grande et Très grande.

Avec un zoom non entier, le trait tombait à cheval sur deux pixels et Qt le
coupait : selon la position de la case, son bord gauche disparaissait, ce qui
se voyait surtout en mode sombre (signalé le 01/11/2026). Le zoom se pose avant
de créer QApplication : chaque essai tourne donc dans son propre processus."""
import os
import subprocess
import sys

import pytest

SCRIPT = r"""
import sys
from PySide6.QtWidgets import QApplication, QCheckBox, QWidget
from comptesbudget.app import appliquer_theme
from comptesbudget.theme import T, choisir_theme

choisir_theme(sys.argv[1])
app = QApplication([])
appliquer_theme(app)
fond = QWidget()
fond.resize(120, 60)
case = QCheckBox(fond)
fond.show()
contour = T["contour"].lower()
ratee = []
for x in range(30):
    case.move(x, 10)
    app.processEvents()
    image = fond.grab().toImage()
    r = image.devicePixelRatio()
    ligne = int((10 + case.height() / 2) * r)
    traits = sum(image.pixelColor(p, ligne).name() == contour
                 for p in range(image.width()))
    if traits < 2:
        ratee.append(x)
print(ratee)
"""


@pytest.mark.parametrize("theme", ["clair", "sombre"])
@pytest.mark.parametrize("zoom", ["1", "1.15", "1.3"])
def test_les_deux_bords_de_la_case_sont_dessines(zoom, theme):
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "QT_SCALE_FACTOR": zoom, "QT_QPA_PLATFORM": "offscreen",
           "PYTHONPATH": racine}
    sortie = subprocess.run([sys.executable, "-c", SCRIPT, theme], env=env,
                            cwd=racine, capture_output=True, text=True,
                            timeout=60)
    assert sortie.returncode == 0, sortie.stderr
    assert sortie.stdout.strip().splitlines()[-1] == "[]"
