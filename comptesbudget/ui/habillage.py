"""Habillage commun des fenêtres secondaires (essai de design moderne).

Option A choisie par l'auteur le 12-12-2026 : un seul habillage, écrit ici,
pour toutes les fenêtres secondaires (saisies, réglages, assistants, boîtes
de message). Fond blanc, étiquettes en gris discret, cases aux coins
arrondis bordées d'un trait fin, petites flèches fines, bouton principal en
bleu plein.

Toutes les règles commencent par « QDialog » : les écrans principaux ne
sont pas touchés (ils ont leurs cartes, posées écran par écran). Une
fenêtre qui pose sa propre feuille de style garde la main : Qt préfère
toujours le style d'un widget à celui de l'application.
"""

import os
import tempfile
from contextlib import contextmanager

from PySide6.QtCore import QEvent, QObject, QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen
from PySide6.QtWidgets import QDialog, QFormLayout, QLabel, QPushButton

from ..theme import T

# Champs de saisie habillés : cases de texte, listes déroulantes, dates,
# nombres. Écrits une fois, repris dans chaque règle. Pas les grandes zones
# de texte (QTextEdit) : les aperçus d'impression en sont, et doivent rester
# clairs comme le papier, même en sombre (vu le 12-12-2026 sur le rapport
# mensuel, tests/test_theme_sombre_ecrans.py).
_CHAMPS = ("QLineEdit", "QComboBox", "QDateEdit", "QTimeEdit",
           "QDoubleSpinBox", "QSpinBox")


def _dans_les_fenetres(types, etat: str = "") -> str:
    """« QDialog QLineEdit, QDialog QComboBox… » pour une liste de types."""
    return ", ".join(f"QDialog {t}{etat}" for t in types)


def _dessiner_fleche(chemin: str, vers_le_bas: bool, couleur: str) -> None:
    """Petit chevron fin, dessiné en 20 × 20 et affiché en 10 × 10 : net
    aussi sur un écran à forte densité."""
    image = QImage(20, 20, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    p = QPainter(image)
    p.setRenderHint(QPainter.Antialiasing, True)
    stylo = QPen(QColor(couleur), 3.2)
    stylo.setCapStyle(Qt.RoundCap)
    stylo.setJoinStyle(Qt.RoundJoin)
    p.setPen(stylo)
    if vers_le_bas:
        points = [QPointF(4, 7), QPointF(10, 13), QPointF(16, 7)]
    else:
        points = [QPointF(4, 13), QPointF(10, 7), QPointF(16, 13)]
    p.drawPolyline(points)
    p.end()
    image.save(chemin, "PNG")


def fleches() -> tuple[str, str]:
    """Chemins des flèches « bas » et « haut », dans la couleur discrète du
    thème en cours. Rangées dans le dossier temporaire de Windows (le nom
    porte la couleur : le clair et le sombre ont chacun les leurs)."""
    dossier = os.path.join(tempfile.gettempdir(), "Pecule-habillage")
    os.makedirs(dossier, exist_ok=True)
    couleur = T["moderne_discret"]
    chemins = []
    for nom, vers_le_bas in (("bas", True), ("haut", False)):
        chemin = os.path.join(dossier, f"{nom}-{couleur.lstrip('#')}.png")
        if not os.path.exists(chemin):
            _dessiner_fleche(chemin, vers_le_bas, couleur)
        # Qt veut des barres obliques, même sous Windows.
        chemins.append(chemin.replace("\\", "/"))
    return chemins[0], chemins[1]


def style_fenetres_secondaires() -> str:
    """La feuille de style. Une fonction et non une constante : les
    couleurs se lisent au moment de l'appel, après le choix du thème."""
    bas, haut = fleches()
    carte, bord = T["moderne_carte"], T["moderne_bord"]
    titre, discret, fond = T["moderne_titre"], T["moderne_discret"], T["moderne_fond"]
    bleu, bleu_survol = T["moderne_principal"], T["moderne_principal_survol"]
    blanc = T["moderne_principal_texte"]
    return f"""
    QDialog {{ background: {carte}; }}
    QDialog QLabel {{ color: {titre}; }}
    QDialog QLabel[etiquette="true"] {{ color: {discret}; }}
    QDialog QCheckBox, QDialog QRadioButton {{ color: {titre}; }}
    QDialog QCheckBox:disabled, QDialog QRadioButton:disabled {{ color: {discret}; }}

    QDialog QTableView, QDialog QTreeView, QDialog QListView {{
        background: {carte}; alternate-background-color: {fond};
        border: 1px solid {bord}; border-radius: 6px; gridline-color: {bord}; }}
    /* Zone défilante (liste de « Catégories proposées ») : la zone, sa vue
       et le panneau posé dedans. Les aperçus d'impression sont d'un autre
       type (QTextBrowser) : ils gardent leur fond de papier. */
    QDialog QScrollArea {{
        background: {carte}; border: 1px solid {bord}; border-radius: 6px; }}
    /* La vue seulement, par son nom interne : une règle plus large
       atteignait la barre de défilement, devenue une bande plate. */
    QDialog QScrollArea > QWidget#qt_scrollarea_viewport,
    QDialog QScrollArea > QWidget#qt_scrollarea_viewport > QWidget {{
        background: {carte}; }}
    QDialog QHeaderView::section {{
        background: {carte}; color: {discret}; border: none;
        border-bottom: 1px solid {bord}; padding: 4px; }}

    QDialog CaseNote {{
        background: {carte}; color: {titre};
        border: 1px solid {bord}; border-radius: 6px; padding: 1px 4px; }}
    QDialog CaseNote:focus {{ border: 1px solid {bleu}; }}

    {_dans_les_fenetres(_CHAMPS)} {{
        background: {carte}; color: {titre};
        border: 1px solid {bord}; border-radius: 6px;
        padding: 5px 8px; min-height: 20px; }}
    {_dans_les_fenetres(_CHAMPS, ":focus")} {{ border: 1px solid {bleu}; }}
    {_dans_les_fenetres(_CHAMPS, ":disabled")} {{
        background: {fond}; color: {discret}; }}

    QDialog QComboBox::drop-down, QDialog QDateEdit::drop-down,
    QDialog QTimeEdit::drop-down {{ border: none; width: 24px; }}
    QDialog QComboBox::down-arrow, QDialog QDateEdit::down-arrow,
    QDialog QTimeEdit::down-arrow {{
        image: url("{bas}"); width: 10px; height: 10px; }}
    QDialog QDoubleSpinBox::up-button, QDialog QDoubleSpinBox::down-button,
    QDialog QSpinBox::up-button, QDialog QSpinBox::down-button,
    QDialog QDateEdit::up-button, QDialog QDateEdit::down-button {{
        border: none; width: 18px; }}
    QDialog QDoubleSpinBox::up-arrow, QDialog QSpinBox::up-arrow,
    QDialog QDateEdit::up-arrow {{
        image: url("{haut}"); width: 8px; height: 8px; }}
    QDialog QDoubleSpinBox::down-arrow, QDialog QSpinBox::down-arrow,
    QDialog QDateEdit::down-arrow {{
        image: url("{bas}"); width: 8px; height: 8px; }}

    QDialog QPushButton {{
        background: {carte}; color: {titre};
        border: 1px solid {bord}; border-radius: 6px; padding: 6px 14px; }}
    QDialog QPushButton:hover {{ background: {fond}; }}
    QDialog QPushButton:disabled {{ color: {discret}; background: {fond}; }}
    QDialog QPushButton:default {{
        background: {bleu}; color: {blanc}; border: 1px solid {bleu}; }}
    QDialog QPushButton:default:hover {{
        background: {bleu_survol}; border: 1px solid {bleu_survol}; }}
    QDialog QPushButton:default:disabled {{
        background: {fond}; color: {discret}; border: 1px solid {bord}; }}
    QDialog QPushButton[compact="true"] {{ padding: 2px; }}
    """


def style_menus_et_listes() -> str:
    """Menus (clic droit, listes du bandeau) et liste de suggestion d'un
    libellé : fond des cartes, trait fin, ligne survolée au bleuté de
    l'écran ouvert. Ils s'ouvrent hors des fenêtres secondaires, d'où ces
    règles à part (contrôle du 16-12-2026 : ils gardaient le crème et le
    brun de l'ancienne allure)."""
    carte, bord = T["moderne_carte"], T["moderne_bord"]
    titre, discret = T["moderne_titre"], T["moderne_discret"]
    choisi_fond, choisi_texte = T["moderne_choisi_fond"], T["moderne_choisi_texte"]
    return f"""
    QMenu {{ background: {carte}; color: {titre};
        border: 1px solid {bord}; padding: 4px; }}
    QMenu::item {{ background: transparent; padding: 6px 28px 6px 12px;
        border-radius: 6px; }}
    QMenu::item:selected {{ background: {choisi_fond}; color: {choisi_texte}; }}
    QMenu::item:disabled {{ color: {discret}; }}
    QMenu::separator {{ height: 1px; background: {bord}; margin: 4px 8px; }}
    QListView#listeSuggestion {{ background: {carte}; color: {titre};
        border: 1px solid {bord}; outline: 0; }}
    QListView#listeSuggestion::item {{ padding: 4px 8px; }}
    QListView#listeSuggestion::item:selected {{
        background: {choisi_fond}; color: {choisi_texte}; }}
    """


def style_ascenseurs() -> str:
    """Barres de défilement (« ascenseurs ») de toute l'application.

    Signalé le 17-12-2026 : en sombre, la poignée ne se voyait pratiquement
    pas. Fusion la peignait de la couleur des cartes, un peu plus foncée que
    sa gouttière (1,09 pour 1 ; 1,11 en clair). La poignée prend la couleur
    du contour des cases à cocher, celle de « ce qu'on clique » (3 pour 1 au
    moins sur la page et sur une carte), et le gris discret au survol. La
    gouttière est transparente : la poignée se pose sur la page.
    Même largeur que Fusion (14 px), pour que rien ne se décale ; plus de
    petites flèches aux deux bouts (la molette et le glisser suffisent).
    Gardé par tests/test_theme_ascenseur.py."""
    poignee, survol = T["contour"], T["moderne_discret"]
    return f"""
    QScrollBar:vertical {{ background: transparent; width: 14px; margin: 0; }}
    QScrollBar:horizontal {{ background: transparent; height: 14px; margin: 0; }}
    QScrollBar::handle:vertical {{ background: {poignee}; min-height: 30px;
        border-radius: 5px; margin: 2px; }}
    QScrollBar::handle:horizontal {{ background: {poignee}; min-width: 30px;
        border-radius: 5px; margin: 2px; }}
    QScrollBar::handle:hover, QScrollBar::handle:pressed {{
        background: {survol}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0;
        border: none; background: transparent; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
    """


# Au-dessous de cette largeur, un bouton (‹ › du rapport, ✕ d'une part de
# ventilation) n'a pas la place du rembourrage ordinaire : son texte
# disparaissait (vu le 12-12-2026).
LARGEUR_BOUTON_ETROIT = 40


def _etiquette_de_formulaire(etiquette: QLabel) -> bool:
    """Vrai si l'étiquette occupe la place « étiquette » d'une ligne de
    formulaire (QFormLayout) : « Date : » devant la case de la date.

    On ne demande PAS à l'étiquette son « copain » (buddy()) : cet appel, fait
    pendant l'affichage, rendait inutilisable pour Python la case de saisie
    d'une liste modifiable voisine, et la garde des majuscules d'une catégorie
    tapée ne marchait plus (vu le 17-12-2026). Le résultat est le même : dans
    Pécule, seuls les formulaires relient une étiquette à sa case."""
    parent = etiquette.parentWidget()
    if parent is None:
        return False
    for formulaire in parent.findChildren(QFormLayout):
        for ligne in range(formulaire.rowCount()):
            place = formulaire.itemAt(ligne, QFormLayout.LabelRole)
            if place is not None and place.widget() is etiquette:
                return True
    return False


class _Reperage(QObject):
    """Marque, au moment où il s'affiche dans une fenêtre secondaire :
    - l'étiquette d'un formulaire (« Date : »…), à mettre en gris. On la
      reconnaît à sa place dans le formulaire (QFormLayout), devant le champ
      qu'elle nomme (voir _etiquette_de_formulaire). Les titres et les
      explications n'y sont pas et restent foncés ;
    - un bouton étroit, à moins rembourrer.
    Au moment de l'affichage, et non de la création : une fenêtre ajoute
    parfois des lignes en cours de route (parts d'une ventilation)."""

    def eventFilter(self, objet, evenement):
        if evenement.type() == QEvent.Show and objet.isWidgetType() \
                and objet.window() is not None \
                and isinstance(objet.window(), QDialog):
            if isinstance(objet, QLabel) and _etiquette_de_formulaire(objet):
                self._marquer(objet, "etiquette")
            elif isinstance(objet, QPushButton) \
                    and objet.maximumWidth() < LARGEUR_BOUTON_ETROIT:
                self._marquer(objet, "compact")
        return False

    @staticmethod
    def _marquer(widget, propriete: str) -> None:
        if widget.property(propriete) is True:
            return
        widget.setProperty(propriete, True)
        # La feuille de style ne relit une propriété qu'à cette condition.
        widget.style().unpolish(widget)
        widget.style().polish(widget)


_reperage = None


def appliquer_habillage(app) -> None:
    """Pose l'habillage sur toute l'application (seules les fenêtres
    secondaires sont visées, voir l'en-tête du module)."""
    global _reperage
    app.setStyleSheet(style_fenetres_secondaires() + style_menus_et_listes()
                      + style_ascenseurs())
    if _reperage is None:
        _reperage = _Reperage()
        app.installEventFilter(_reperage)


@contextmanager
def reperage_suspendu(app):
    """Met le repérage en pause, le temps de construire la fenêtre principale.

    Le repérage est appelé pour CHAQUE événement de l'application, et la
    construction des écrans en produit environ 25 000 (mesuré le 27-12-2026).
    Aucun ne le concerne : il ne marque que ce qui s'affiche dans une fenêtre
    secondaire, et aucune ne s'ouvre à ce moment-là. Il reprend toujours,
    même si la construction échoue."""
    if _reperage is not None:
        app.removeEventFilter(_reperage)
    try:
        yield
    finally:
        if _reperage is not None:
            app.installEventFilter(_reperage)
