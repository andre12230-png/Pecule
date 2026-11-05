"""La case « Note » des fenêtres de saisie, avec le correcteur d'orthographe.

Une case d'une seule ligne, comme l'ancienne (QLineEdit), qui souligne en
rouge ondulé les mots inconnus et propose au clic droit :
- jusqu'à 5 corrections ;
- « Ajouter au dictionnaire » ;
- « Ignorer ».

La case d'une ligne de Qt (QLineEdit) ne sait pas souligner un seul mot. On
prend donc une case de texte (QPlainTextEdit) réglée pour se conduire comme
elle :
- elle garde une seule ligne : un retour à la ligne collé devient une espace ;
- Entrée valide la fenêtre au lieu d'aller à la ligne ;
- Tab passe à la case suivante ;
- elle garde une longueur maximale ;
- elle répond aux mêmes commandes : text(), setText(), setMaxLength(). Le
  reste du code, dont la protection des saisies non enregistrées, ne voit
  donc pas la différence.

Sans le module pyspellchecker, la case marche pareil, sans rien souligner
(correcteur facultatif, décision du 05-11-2026).
"""

import os
from typing import Iterable, Optional, Tuple

from PySide6.QtCore import Qt
from PySide6.QtGui import (QColor, QSyntaxHighlighter, QTextCharFormat,
                           QTextCursor)
from PySide6.QtWidgets import QLineEdit, QMenu, QMessageBox, QPlainTextEdit

from ..erreurs import erreur_en_clair
from ..orthographe import NOM_FICHIER_MOTS_PERSO, Correcteur
from ..theme import T

# Le correcteur de la séance : un seul pour toutes les fenêtres, pour ne
# charger le dictionnaire et le fichier personnel qu'une fois.
_correcteur_session = None


def _chemin_mots_perso() -> str:
    """Le dictionnaire personnel, rangé à côté de la base (comptes.db)."""
    from ..constants import DB_PATH
    return os.path.join(os.path.dirname(DB_PATH), NOM_FICHIER_MOTS_PERSO)


def correcteur_de_session() -> Correcteur:
    global _correcteur_session
    if _correcteur_session is None:
        _correcteur_session = Correcteur(_chemin_mots_perso())
    return _correcteur_session


def _une_ligne(texte: str) -> str:
    """Les retours à la ligne et tabulations deviennent des espaces."""
    for c in ("\r\n", "\n", "\r", "\t", " ", " "):
        texte = texte.replace(c, " ")
    return texte


class _Surligneur(QSyntaxHighlighter):
    """Souligne les mots inconnus à chaque changement du texte."""

    def __init__(self, document, correcteur: Correcteur):
        super().__init__(document)
        self._correcteur = correcteur
        self._forme = QTextCharFormat()
        self._forme.setUnderlineStyle(QTextCharFormat.WaveUnderline)
        # Le rouge des dépenses du thème : lisible en clair comme en sombre.
        self._forme.setUnderlineColor(QColor(T["debit"]))

    def highlightBlock(self, texte: str) -> None:
        for debut, longueur in self._correcteur.fautes(texte):
            self.setFormat(debut, longueur, self._forme)


class CaseNote(QPlainTextEdit):
    """Case de saisie d'une ligne, avec correction d'orthographe."""

    def __init__(self, parent=None, correcteur: Optional[Correcteur] = None):
        super().__init__(parent)
        self._correcteur = correcteur or correcteur_de_session()
        self._longueur_max = 32767          # comme QLineEdit par défaut
        self.setTabChangesFocus(True)
        self.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.document().setDocumentMargin(2)
        # Même hauteur qu'une case d'une ligne ordinaire, à la même police.
        modele = QLineEdit()
        modele.setFont(self.font())
        self._hauteur = modele.sizeHint().height()
        self.setFixedHeight(self._hauteur)
        self._surligneur = _Surligneur(self.document(), self._correcteur)

    # --- Les commandes de l'ancienne case (QLineEdit) --------------------------

    def text(self) -> str:
        return self.toPlainText()

    def setText(self, texte: str) -> None:
        self.setPlainText(_une_ligne(texte or "")[:self._longueur_max])
        self.moveCursor(QTextCursor.End)

    def setMaxLength(self, longueur: int) -> None:
        self._longueur_max = longueur
        if len(self.toPlainText()) > longueur:
            self.setText(self.toPlainText())

    def maxLength(self) -> int:
        return self._longueur_max

    def sizeHint(self):
        taille = super().sizeHint()
        taille.setHeight(self._hauteur)
        return taille

    def minimumSizeHint(self):
        taille = super().minimumSizeHint()
        taille.setHeight(self._hauteur)
        return taille

    # --- Une seule ligne, une longueur maximale --------------------------------

    def _place_restante(self) -> int:
        """Combien de caractères on peut encore taper (la sélection, qui
        sera remplacée, compte comme de la place libre)."""
        choisis = len(self.textCursor().selectedText())
        return self._longueur_max - len(self.toPlainText()) + choisis

    def keyPressEvent(self, event) -> None:
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            # Comme une case d'une ligne : Entrée est pour la fenêtre (bouton
            # « Enregistrer »), pas pour aller à la ligne.
            event.ignore()
            return
        texte = event.text()
        if (texte and texte.isprintable()
                and not (event.modifiers() & (Qt.ControlModifier | Qt.AltModifier))
                and self._place_restante() < len(texte)):
            event.accept()                  # case pleine : la frappe est refusée
            return
        super().keyPressEvent(event)

    def insertFromMimeData(self, source) -> None:
        """Coller (ou glisser) : sur une ligne, et coupé à la place restante."""
        texte = _une_ligne(source.text() if source.hasText() else "")
        texte = texte[:max(0, self._place_restante())]
        if texte:
            self.textCursor().insertText(texte)

    def canInsertFromMimeData(self, source) -> bool:
        return source.hasText()

    # --- Le correcteur ------------------------------------------------------------

    def ajouter_mots_connus(self, textes: Iterable[str]) -> None:
        """Ne souligne pas les mots de ces textes (libellés, catégories...)."""
        self._correcteur.ajouter_mots_connus(textes)
        self._surligneur.rehighlight()

    def _faute_a(self, position: int) -> Optional[Tuple[int, int]]:
        """La faute (début, longueur) qui contient la position, s'il y en a une."""
        for debut, longueur in self._correcteur.fautes(self.toPlainText()):
            if debut <= position <= debut + longueur:
                return debut, longueur
        return None

    def _remplacer(self, debut: int, longueur: int, nouveau: str) -> None:
        curseur = self.textCursor()
        curseur.setPosition(debut)
        curseur.setPosition(debut + longueur, QTextCursor.KeepAnchor)
        curseur.insertText(nouveau)          # Ctrl+Z le défait, comme une frappe
        self.setTextCursor(curseur)

    def _ajouter_au_dictionnaire(self, mot: str) -> None:
        try:
            self._correcteur.ajouter_au_dictionnaire(mot)
        except OSError as e:
            QMessageBox.warning(
                self, "Mot non retenu",
                f"{erreur_en_clair(e)}\n\nLe mot « {mot} » est accepté jusqu'à "
                "la fermeture de Pécule, mais il n'a pas pu être retenu pour "
                "les prochaines fois.")
        self._surligneur.rehighlight()

    def _ignorer(self, mot: str) -> None:
        self._correcteur.ignorer(mot)
        self._surligneur.rehighlight()

    def menu_pour(self, point) -> QMenu:
        """Le menu du clic droit au point donné (coordonnées de la case).

        Sur un mot souligné, les corrections et les deux choix du
        dictionnaire viennent en tête, puis le menu habituel (Annuler,
        Couper, Copier, Coller...). Construit à part de son affichage pour
        pouvoir être essayé sans clic.
        """
        menu = self.createStandardContextMenu(point)
        position = self.cursorForPosition(point).position()
        faute = self._faute_a(position)
        if faute is None:
            return menu
        debut, longueur = faute
        mot = self.toPlainText()[debut:debut + longueur]
        premiere = menu.actions()[0] if menu.actions() else None
        suggestions = self._correcteur.suggestions(mot, 5)
        actions = []
        for proposition in suggestions:
            action = menu.addAction(proposition)
            police = action.font()
            police.setBold(True)
            action.setFont(police)
            action.triggered.connect(
                lambda _=False, p=proposition: self._remplacer(debut, longueur, p))
            actions.append(action)
        if not suggestions:
            vide = menu.addAction("Aucune correction proposée")
            vide.setEnabled(False)
            actions.append(vide)
        ajouter = menu.addAction(f"Ajouter « {mot} » au dictionnaire")
        ajouter.triggered.connect(lambda: self._ajouter_au_dictionnaire(mot))
        ignorer = menu.addAction(f"Ignorer « {mot} » jusqu'à la fermeture")
        ignorer.triggered.connect(lambda: self._ignorer(mot))
        actions += [ajouter, ignorer]
        # addAction les a mises en bas : on les remonte en tête du menu.
        for action in actions:
            menu.removeAction(action)
        menu.insertActions(premiere, actions)
        if premiere is not None:
            menu.insertSeparator(premiere)
        return menu

    def contextMenuEvent(self, event) -> None:
        menu = self.menu_pour(event.pos())
        menu.exec(event.globalPos())
        menu.deleteLater()
