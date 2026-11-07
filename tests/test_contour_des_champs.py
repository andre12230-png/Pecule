"""En mode sombre, les cases de saisie et les listes déroulantes ont un contour
visible.

Le style Fusion leur dessinait un bord presque noir sur une page presque
noire : dans la barre des filtres des Opérations, on ne voyait plus où
cliquer (signalé le 07-11-2026). La charte veut, pour ce qu'on clique, le
contour des contrôles T["contour"] (3 pour 1 sur la page).

Le zoom se pose avant de créer QApplication : chaque essai tourne donc dans
son propre processus, comme tests/test_contour_des_cases.py."""
import os
import subprocess
import sys

import pytest

SCRIPT = r"""
import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QApplication, QComboBox, QDateEdit, QLineEdit,
                               QWidget)
from comptesbudget.app import appliquer_theme
from comptesbudget.theme import T, choisir_theme

choisir_theme("sombre")
app = QApplication([])
appliquer_theme(app)
contour = T["contour"].lower()
ratees = []
for classe in (QLineEdit, QComboBox, QDateEdit):
    fond = QWidget()
    fond.resize(240, 60)
    champ = classe(fond)
    # Seul dans sa fenêtre, le champ prendrait le clavier : il garderait
    # alors le cadre bleu de Fusion (voulu), pas le contour examiné ici.
    champ.setFocusPolicy(Qt.NoFocus)
    if classe is QComboBox:
        champ.addItems(["Toutes", "Pointées"])
    champ.resize(180, champ.sizeHint().height())
    champ.move(20, 10)
    fond.show()
    app.processEvents()
    image = fond.grab().toImage()
    r = image.devicePixelRatio()
    # Une ligne horizontale au milieu du champ : elle doit croiser le
    # contour à gauche ET à droite.
    ligne = int((10 + champ.height() / 2) * r)
    traits = sum(image.pixelColor(p, ligne).name() == contour
                 for p in range(image.width()))
    if traits < 2:
        ratees.append(classe.__name__)
print(ratees)
"""


@pytest.mark.parametrize("zoom", ["1", "1.15", "1.3"])
def test_champs_et_listes_ont_un_contour_en_sombre(zoom):
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "QT_SCALE_FACTOR": zoom, "QT_QPA_PLATFORM": "offscreen",
           "PYTHONPATH": racine}
    sortie = subprocess.run([sys.executable, "-c", SCRIPT], env=env,
                            cwd=racine, capture_output=True, text=True,
                            timeout=60)
    assert sortie.returncode == 0, sortie.stderr
    assert sortie.stdout.strip().splitlines()[-1] == "[]"
