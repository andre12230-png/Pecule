"""Boutons segmentés : quelques choix côte à côte, un seul coché, choisis
d'un clic (essai de design moderne de l'onglet Opérations, 11-12-2026).

Ils remplacent une liste déroulante courte (Sens : Tous, Débit, Crédit) :
on voit tous les choix sans ouvrir de liste, et un clic suffit. Pour que le
reste du code n'ait pas à changer, ils se lisent et se posent comme une
liste déroulante : currentText(), setCurrentText(), currentTextChanged…
"""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QPushButton

from ..theme import T


class BoutonsSegmentes(QFrame):
    """Rangée de boutons dont un seul est coché à la fois."""

    currentTextChanged = Signal(str)
    currentIndexChanged = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("boutonsSegmentes")
        # Une piste gris pâle ; le choix en cours ressort en blanc, en gras.
        self.setStyleSheet(
            f"QFrame#boutonsSegmentes {{ background: {T['moderne_piste']}; "
            f"border: 1px solid {T['moderne_bord']}; border-radius: 8px; }}"
            f"QPushButton {{ background: transparent; border: none; "
            f"border-radius: 6px; padding: 3px 10px; "
            f"color: {T['moderne_discret']}; }}"
            f"QPushButton:hover {{ color: {T['moderne_titre']}; }}"
            f"QPushButton:checked {{ background: {T['moderne_carte']}; "
            f"color: {T['moderne_titre']}; font-weight: 600; }}"
            f"QPushButton:focus {{ border: 1px solid {T['selection']}; }}")
        self._rangee = QHBoxLayout(self)
        self._rangee.setContentsMargins(2, 2, 2, 2)
        self._rangee.setSpacing(2)
        self._groupe = QButtonGroup(self)
        self._groupe.setExclusive(True)
        self._groupe.idClicked.connect(self._clic)
        self._index = -1

    # ── Remplissage ─────────────────────────────────────────────────
    def addItem(self, texte: str) -> None:
        bouton = QPushButton(texte)
        bouton.setCheckable(True)
        self._groupe.addButton(bouton, len(self._groupe.buttons()))
        self._rangee.addWidget(bouton)
        # Le premier choix est coché d'office, comme dans une liste.
        if self._index < 0:
            self._index = 0
            bouton.setChecked(True)

    def addItems(self, textes) -> None:
        for texte in textes:
            self.addItem(texte)

    def boutons(self) -> list:
        return list(self._groupe.buttons())

    # ── Lecture et choix, comme une liste déroulante ────────────────
    def count(self) -> int:
        return len(self._groupe.buttons())

    def itemText(self, index: int) -> str:
        bouton = self._groupe.button(index)
        return bouton.text() if bouton is not None else ""

    def findText(self, texte: str) -> int:
        return next((i for i in range(self.count())
                     if self.itemText(i) == texte), -1)

    def currentIndex(self) -> int:
        return self._index

    def currentText(self) -> str:
        return self.itemText(self._index)

    def setCurrentIndex(self, index: int) -> None:
        if not 0 <= index < self.count() or index == self._index:
            return
        self._groupe.button(index).setChecked(True)
        self._changer(index)

    def setCurrentText(self, texte: str) -> None:
        """Choix absent : rien ne change (comme une liste déroulante)."""
        self.setCurrentIndex(self.findText(texte))

    # ── Interne ─────────────────────────────────────────────────────
    def _clic(self, index: int) -> None:
        if index != self._index:
            self._changer(index)

    def _changer(self, index: int) -> None:
        self._index = index
        self.currentIndexChanged.emit(index)
        self.currentTextChanged.emit(self.itemText(index))
