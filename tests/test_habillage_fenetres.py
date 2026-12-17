"""Habillage commun des fenêtres secondaires (essai de design moderne,
branche essai-design-moderne, option A choisie par l'auteur le 12-12-2026).

Chaque test a été écrit avant le code et vu en échec.
"""
import re

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QDialogButtonBox, QPushButton

from comptesbudget.theme import CLAIR, SOMBRE


def _regles(qss: str) -> list[str]:
    """Les sélecteurs de chaque règle de la feuille de style."""
    sans_commentaires = re.sub(r"/\*.*?\*/", "", qss, flags=re.S)
    return [s.strip() for bloc in re.findall(r"([^{}]+)\{[^{}]*\}", sans_commentaires)
            for s in bloc.split(",") if s.strip()]


def _luminance(hexa: str) -> float:
    c = QColor(hexa)
    def canal(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * canal(c.red()) + 0.7152 * canal(c.green()) + 0.0722 * canal(c.blue())


def _contraste(a: str, b: str) -> float:
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def test_toutes_les_regles_visent_les_fenetres_secondaires():
    """Rien ne doit toucher aux écrans principaux : chaque règle commence
    par QDialog (les boîtes de message en sont aussi)."""
    from comptesbudget.ui.habillage import style_fenetres_secondaires
    selecteurs = _regles(style_fenetres_secondaires())
    assert len(selecteurs) > 10
    for s in selecteurs:
        assert s.startswith(("QDialog", "QMessageBox")), s


def test_couleurs_lues_a_l_appel(qapp):
    from comptesbudget import theme
    from comptesbudget.ui.habillage import style_fenetres_secondaires
    assert CLAIR["moderne_carte"] in style_fenetres_secondaires()
    theme.choisir_theme("sombre")
    qss = style_fenetres_secondaires()
    assert SOMBRE["moderne_carte"] in qss
    assert SOMBRE["moderne_bord"] in qss


@pytest.mark.parametrize("palette", [CLAIR, SOMBRE])
def test_bouton_principal_lisible(palette):
    """Texte du bouton principal sur son fond bleu : au moins 4,5 pour 1."""
    assert _contraste(palette["moderne_principal_texte"],
                      palette["moderne_principal"]) >= 4.5
    assert _contraste(palette["moderne_principal_texte"],
                      palette["moderne_principal_survol"]) >= 4.5


@pytest.mark.parametrize("palette", [CLAIR, SOMBRE])
def test_etiquettes_grises_lisibles(palette):
    assert _contraste(palette["moderne_discret"], palette["moderne_carte"]) >= 4.5


def test_fleches_dessinees_dans_la_couleur_du_theme(qapp):
    """Images PNG dessinées au démarrage (pas de SVG : l'exe n'a besoin
    d'aucun module d'image en plus)."""
    from PySide6.QtGui import QImage
    from comptesbudget.ui.habillage import fleches
    bas, haut = fleches()
    assert bas != haut
    for chemin in (bas, haut):
        assert CLAIR["moderne_discret"].lstrip("#") in chemin
        image = QImage(chemin)
        assert not image.isNull()
        # Le trait est bien de la couleur discrète du thème.
        couleurs = {image.pixelColor(x, y).name().upper()
                    for x in range(20) for y in range(20)
                    if image.pixelColor(x, y).alpha() == 255}
        assert CLAIR["moderne_discret"].upper() in couleurs


def test_appliquer_theme_pose_l_habillage(qapp):
    from comptesbudget.app import appliquer_theme
    try:
        appliquer_theme(qapp)
        assert "QDialog" in qapp.styleSheet()
        assert CLAIR["moderne_principal"] in qapp.styleSheet()
    finally:
        qapp.setStyleSheet("")


@pytest.fixture
def habille(qapp):
    """L'habillage posé comme au démarrage, retiré après le test."""
    from comptesbudget.app import appliquer_theme
    appliquer_theme(qapp)
    yield qapp
    qapp.setStyleSheet("")


def _montrer(qapp, fenetre):
    fenetre.setAttribute(Qt.WA_DontShowOnScreen, True)
    fenetre.show()
    qapp.processEvents()
    return fenetre


# ── Défauts vus sur les captures du 12-12-2026, écrits avant correction ──
def test_seules_les_etiquettes_des_formulaires_sont_grises(habille):
    """Les titres et les explications restent foncés (« À propos » devenait
    pâle) ; seules les étiquettes « Date : », « Montant : »… sont grises."""
    from comptesbudget.ui.a_propos import AProposDialog
    from comptesbudget.ui.dialogs import TxDialog
    from PySide6.QtWidgets import QLabel
    d = _montrer(habille, TxDialog(None, None, ["Alimentation"], []))
    etiquette = d.layout().labelForField(d.date_edit)
    assert etiquette.property("etiquette") is True
    assert etiquette.palette().color(etiquette.foregroundRole()).name().upper() \
        == CLAIR["moderne_discret"].upper()
    a = _montrer(habille, AProposDialog())
    for lbl in a.findChildren(QLabel):
        if lbl.text().strip() and lbl.pixmap().isNull():
            assert lbl.property("etiquette") is not True, lbl.text()
            couleur = lbl.palette().color(lbl.foregroundRole()).name().upper()
            assert couleur != CLAIR["moderne_discret"].upper(), lbl.text()


def test_case_desactivee_reste_grisee():
    from comptesbudget.ui.habillage import style_fenetres_secondaires
    qss = style_fenetres_secondaires()
    assert re.search(r"QDialog QCheckBox:disabled[^{]*\{[^}]*"
                     + CLAIR["moderne_discret"], qss)


def test_bouton_etroit_garde_son_texte(habille):
    """La croix ✕ de la ventilation (32 px) se réduisait à un point."""
    from comptesbudget.ui.dialogs import VentilationDialog
    tx = {"id": "t", "date": "2026-11-03", "date_valeur": "2026-11-03",
          "montant": -60.0, "libelle": "STATION", "categorie": "Transport"}
    v = _montrer(habille, VentilationDialog(None, tx, [], ["Transport"], [tx]))
    # La croix de la première part est cachée exprès : seules les visibles.
    croix = [b for b in v.findChildren(QPushButton)
             if b.text() == "✕" and b.isVisible()]
    assert croix
    for b in croix:
        assert b.property("compact") is True
        assert b.sizeHint().width() <= b.width() + 2 or b.width() >= 24


def test_bouton_principal_desactive_n_est_pas_bleu(habille):
    """« Enregistrer » grisé restait bleu : on le croyait cliquable."""
    from comptesbudget.ui.dialogs import VentilationDialog
    tx = {"id": "t", "date": "2026-11-03", "date_valeur": "2026-11-03",
          "montant": -60.0, "libelle": "STATION", "categorie": "Transport"}
    v = _montrer(habille, VentilationDialog(None, tx, [], ["Transport"], [tx]))
    b = next(b for b in v.findChildren(QPushButton) if b.text() == "Enregistrer")
    assert not b.isEnabled()
    image = v.grab().toImage()
    p = b.mapTo(v, b.rect().topLeft())
    assert image.pixelColor(p.x() + 4, p.y() + b.height() // 2).name().upper() \
        != CLAIR["moderne_principal"].upper()


def test_tableaux_au_fond_de_la_fenetre(qapp):
    """En sombre, les tableaux gardaient le fond brun de l'ancien thème sur
    le fond neuf de la fenêtre (captures du 12-12-2026)."""
    from comptesbudget import theme
    from comptesbudget.ui.habillage import style_fenetres_secondaires
    theme.choisir_theme("sombre")
    qss = style_fenetres_secondaires()
    regle = re.search(r"QDialog QTableView[^{]*\{([^}]*)\}", qss)
    assert regle and SOMBRE["moderne_carte"] in regle.group(1)
    assert SOMBRE["moderne_fond"] in regle.group(1)     # une ligne sur deux
    assert re.search(r"QDialog QHeaderView::section[^{]*\{[^}]*"
                     + SOMBRE["moderne_discret"], qss)


def test_zone_defilante_au_fond_de_la_fenetre(habille, tmp_path):
    """La liste de « Catégories proposées » gardait un fond ivoire dans la
    fenêtre blanche (captures du 12-12-2026)."""
    from PySide6.QtWidgets import QScrollArea
    from comptesbudget.database import Database
    from comptesbudget.ui.dialogs import CategoriesMasqueesDialog
    d = _montrer(habille, CategoriesMasqueesDialog(None, Database(str(tmp_path / "c.db"))))
    zone = d.findChild(QScrollArea)
    vue = zone.viewport()
    image = d.grab().toImage()
    # Tout en bas à droite de la zone, loin des textes et des cases.
    coin = vue.mapTo(d, vue.rect().bottomRight())
    assert image.pixelColor(coin.x() - 3, coin.y() - 3).name().upper() \
        == CLAIR["moderne_carte"].upper()


def test_case_note_habillee():
    from comptesbudget.ui.habillage import style_fenetres_secondaires
    assert "QDialog CaseNote" in style_fenetres_secondaires()


def test_rendu_de_la_saisie_d_une_operation(qapp):
    """Dans la vraie fenêtre : fond blanc, bouton « Enregistrer » en bleu."""
    from comptesbudget.app import appliquer_theme
    from comptesbudget.ui.dialogs import TxDialog
    try:
        appliquer_theme(qapp)
        d = TxDialog(None, None, ["Alimentation"], [])
        d.setAttribute(Qt.WA_DontShowOnScreen, True)
        d.show()
        qapp.processEvents()
        image = d.grab().toImage()
        assert image.pixelColor(4, 4).name().upper() == CLAIR["moderne_carte"].upper()
        b = d.btns.button(QDialogButtonBox.Save) or d.btns.button(QDialogButtonBox.Ok)
        assert b is not None and b.isDefault()
        centre = b.mapTo(d, b.rect().center())
        # Un peu à gauche du centre, pour tomber sur le fond et non le texte.
        point = centre.x() - b.width() // 2 + 6, centre.y()
        assert image.pixelColor(*point).name().upper() == CLAIR["moderne_principal"].upper()
    finally:
        qapp.setStyleSheet("")


# ── Défaut vu le 17-12-2026, écrit avant correction ──
def test_case_de_saisie_reste_utilisable_apres_l_affichage(habille):
    """Repérer l'étiquette « Catégorie : » ne doit pas abîmer la case voisine.
    Le repérage demandait à l'étiquette son « copain » (buddy()) : cet appel,
    fait pendant l'affichage, rendait inutilisable pour Python la case de
    saisie d'une liste modifiable (« Internal C++ object already deleted »).
    La garde des majuscules d'une catégorie tapée, qui garde cette case,
    ne marchait plus : « Alimentation » redevenait « ALIMENTATION »."""
    from PySide6.QtWidgets import QComboBox, QDialog, QFormLayout, QLabel
    from shiboken6 import isValid
    fenetre = QDialog()
    formulaire = QFormLayout(fenetre)
    liste = QComboBox()
    liste.setEditable(True)
    liste.addItems(["ALIMENTATION"])
    formulaire.addRow("Catégorie :", liste)
    formulaire.addRow(QLabel("Un titre sans case"))
    case = liste.lineEdit()          # gardée avant l'affichage
    _montrer(habille, fenetre)
    assert isValid(case)
    assert case.text() == "ALIMENTATION"
    # Le repérage marche toujours : l'étiquette est grise, le titre non.
    assert formulaire.labelForField(liste).property("etiquette") is True
    titre = formulaire.itemAt(1, QFormLayout.SpanningRole).widget()
    assert titre.property("etiquette") is not True
    # Une ligne ajoutée après l'ouverture (part de ventilation) est repérée.
    autre = QComboBox()
    autre.setEditable(True)
    formulaire.addRow("Ajoutée ensuite :", autre)
    habille.processEvents()
    assert formulaire.labelForField(autre).property("etiquette") is True
