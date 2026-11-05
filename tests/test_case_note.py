"""La case « Note » avec le correcteur d'orthographe, dans les vraies fenêtres.

La case d'une ligne (QLineEdit) a été remplacée par une case de texte réglée
sur une ligne (CaseNote), pour pouvoir souligner les fautes. Ces tests
vérifient deux choses :
- qu'elle se conduit comme l'ancienne : Entrée valide la fenêtre, une seule
  ligne, 200 caractères au plus, saisie non enregistrée protégée ;
- que le correcteur marche : soulignement, clic droit, dictionnaire.

Phrases et noms inventés. Le dictionnaire personnel est dans un dossier
temporaire (conftest.py, dictionnaire_perso_temporaire).
"""
import pytest
from PySide6.QtCore import QMimeData, Qt
from PySide6.QtGui import QTextCharFormat
from PySide6.QtTest import QTest

import comptesbudget.ui.dialogs as module_dialogs
from comptesbudget import orthographe
from comptesbudget.ui import case_note
from comptesbudget.ui.case_note import CaseNote
from comptesbudget.ui.dialogs import TxDialog, VirementDialog

avec_dictionnaire = pytest.mark.skipif(
    not orthographe.disponible(),
    reason="module pyspellchecker absent (Python < 3.10 ou pas installé)")

COMPTES = [{"id": "c1", "nom": "Compte courant"},
           {"id": "c2", "nom": "Livret Zorbec"}]


def _soulignes(case):
    """Les morceaux soulignés en vague dans la case, tels qu'affichés."""
    bloc = case.document().firstBlock()
    texte = bloc.text()
    return [texte[f.start:f.start + f.length]
            for f in bloc.layout().formats()
            if f.format.underlineStyle() == QTextCharFormat.WaveUnderline]


def _taper(case, texte):
    """Tape `texte` lettre par lettre, accents compris.

    QTest.keyClicks fait planter Python dès qu'il rencontre une lettre
    accentuée (constaté le 05-11-2026 avec PySide6 sous Python 3.14, même sur
    une case Qt ordinaire). On envoie donc nous-mêmes, pour chaque lettre,
    l'événement « touche appuyée » qui porte le caractère, comme le fait
    Windows quand on tape au clavier.
    """
    from PySide6.QtCore import QEvent
    from PySide6.QtGui import QKeyEvent
    from PySide6.QtWidgets import QApplication
    for lettre in texte:
        for genre in (QEvent.KeyPress, QEvent.KeyRelease):
            QApplication.sendEvent(
                case, QKeyEvent(genre, 0, Qt.NoModifier, lettre))


def _point_du_mot(case, mot):
    """Un point (coordonnées de la case) au milieu du mot, pour le clic droit."""
    debut = case.toPlainText().index(mot)
    curseur = case.textCursor()
    curseur.setPosition(debut + len(mot) // 2)
    return case.cursorRect(curseur).center()


@pytest.fixture(autouse=True)
def fermer_sans_question(qapp):
    """Après le test, les fenêtres restées ouvertes se ferment sans demander
    « Saisie non enregistrée » (la note tapée l'aurait demandé, à raison)."""
    yield
    for w in qapp.topLevelWidgets():
        if hasattr(w, "_saisie_initiale"):
            w._saisie_initiale = None


@pytest.fixture
def fenetre(qapp):
    dlg = TxDialog(None, None, ["Alimentation"], [
        {"libelle": "CB BRIOVAL MARKET", "categorie": "Alimentation",
         "sous_cat": "Supérette"}])
    dlg.show()
    return dlg


# --- Elle remplace l'ancienne case sans rien changer au reste ------------------

def test_les_deux_fenetres_ont_la_nouvelle_case(qapp):
    assert isinstance(TxDialog(None, None, ["Revenus"], []).note, CaseNote)
    assert isinstance(VirementDialog(None, COMPTES, "c1").note, CaseNote)


def test_la_note_tapee_est_enregistree(fenetre):
    QTest.keyClicks(fenetre.note, "Cadeau pour Linette")
    assert fenetre.values()["info"] == "Cadeau pour Linette"


def test_une_note_existante_est_reprise(qapp):
    tx = {"id": 1, "date": "2026-03-12", "libelle": "LOYER", "montant": -500.0,
          "categorie": "Logement", "info": "Loyer de mars"}
    dlg = TxDialog(None, tx, ["Logement"], [tx])
    assert dlg.note.text() == "Loyer de mars"
    assert dlg.values()["info"] == "Loyer de mars"


def test_une_seule_ligne_de_haut(fenetre):
    from PySide6.QtWidgets import QLineEdit
    ligne = QLineEdit()
    ligne.setFont(fenetre.note.font())
    assert fenetre.note.height() == fenetre.note.sizeHint().height()
    assert abs(fenetre.note.height() - ligne.sizeHint().height()) <= 6


def test_entree_valide_la_fenetre_sans_aller_a_la_ligne(qapp):
    dlg = VirementDialog(None, COMPTES, "c1")
    dlg.montant.setValue(10.0)
    dlg.show()
    fermes = []
    dlg.finished.connect(fermes.append)
    dlg.note.setFocus()
    QTest.keyClicks(dlg.note, "Epargne")
    QTest.keyClick(dlg.note, Qt.Key_Return)
    assert "\n" not in dlg.note.toPlainText()
    assert fermes == [1]          # 1 = enregistré, comme avec l'ancienne case


def test_tab_passe_a_la_case_suivante(fenetre):
    assert fenetre.note.tabChangesFocus()


def test_deux_cents_caracteres_au_plus_a_la_frappe(fenetre):
    fenetre.note.setText("a" * 199)
    QTest.keyClicks(fenetre.note, "bcd")
    assert fenetre.note.text() == "a" * 199 + "b"


def test_coller_plusieurs_lignes_donne_une_ligne_coupee_a_200(fenetre):
    donnees = QMimeData()
    donnees.setText("Première ligne\nseconde ligne\r\n" + "x" * 300)
    fenetre.note.insertFromMimeData(donnees)
    texte = fenetre.note.text()
    assert "\n" not in texte and "\r" not in texte
    assert texte.startswith("Première ligne seconde ligne")
    assert len(texte) == 200


def test_settext_coupe_aussi_a_200(fenetre):
    fenetre.note.setText("y" * 250)
    assert len(fenetre.note.text()) == 200


def test_une_note_tapee_demande_avant_de_fermer(fenetre, monkeypatch):
    posees = []
    monkeypatch.setattr(module_dialogs, "confirmer",
                        lambda *a, **k: posees.append(a[1]) or False)
    QTest.keyClicks(fenetre.note, "une note")
    fenetre.reject()
    assert posees == ["Saisie non enregistrée"]
    assert fenetre.isVisible()


# --- Le correcteur ---------------------------------------------------------------

@avec_dictionnaire
def test_une_faute_est_soulignee_le_reste_non(fenetre):
    QTest.keyClicks(fenetre.note, "Remboursemnt de la mutuelle")
    assert _soulignes(fenetre.note) == ["Remboursemnt"]


@avec_dictionnaire
def test_les_mots_des_libelles_et_categories_ne_sont_pas_soulignes(fenetre):
    _taper(fenetre.note, "Courses Brioval, rayon supérette")
    assert fenetre.note.text() == "Courses Brioval, rayon supérette"
    assert _soulignes(fenetre.note) == []


@avec_dictionnaire
def test_les_accents_tapes_au_clavier_arrivent_et_sont_verifies(fenetre):
    _taper(fenetre.note, "Échéance réglée, trop-perçu dû à ma sœur ; électricté")
    assert fenetre.note.text() == ("Échéance réglée, trop-perçu dû à ma sœur ; "
                                   "électricté")
    assert _soulignes(fenetre.note) == ["électricté"]


@avec_dictionnaire
def test_les_noms_des_comptes_ne_sont_pas_soulignes(qapp):
    dlg = VirementDialog(None, COMPTES, "c1")
    dlg.note.setText("Vers le livret Zorbec")
    assert _soulignes(dlg.note) == []


@avec_dictionnaire
def test_clic_droit_propose_et_applique_la_correction(fenetre):
    fenetre.note.setText("Remboursemnt de la mutuelle")
    menu = fenetre.note.menu_pour(_point_du_mot(fenetre.note, "Remboursemnt"))
    textes = [a.text() for a in menu.actions()]
    assert textes[0] == "Remboursement"
    assert "Ajouter « Remboursemnt » au dictionnaire" in textes
    # Le menu habituel (Copier, Coller...) est toujours là, en dessous.
    assert len(textes) > 4
    menu.actions()[0].trigger()
    assert fenetre.note.text() == "Remboursement de la mutuelle"
    assert _soulignes(fenetre.note) == []
    fenetre.note.undo()                     # Ctrl+Z défait la correction
    assert fenetre.note.text() == "Remboursemnt de la mutuelle"


@avec_dictionnaire
def test_clic_droit_hors_faute_donne_le_menu_habituel(fenetre):
    fenetre.note.setText("Remboursemnt de la mutuelle")
    menu = fenetre.note.menu_pour(_point_du_mot(fenetre.note, "mutuelle"))
    assert not any("dictionnaire" in a.text() for a in menu.actions())


@avec_dictionnaire
def test_ajouter_au_dictionnaire_retient_le_mot(fenetre):
    fenetre.note.setText("Visite chez Plumetot")
    assert _soulignes(fenetre.note) == ["Plumetot"]
    menu = fenetre.note.menu_pour(_point_du_mot(fenetre.note, "Plumetot"))
    ajouter = next(a for a in menu.actions() if "dictionnaire" in a.text())
    ajouter.trigger()
    assert _soulignes(fenetre.note) == []
    # Écrit dans le fichier temporaire du test, jamais à côté de la vraie base.
    with open(case_note._chemin_mots_perso(), encoding="utf-8") as f:
        assert "plumetot" in f.read().splitlines()
    # Une autre fenêtre ne le souligne pas non plus.
    autre = TxDialog(None, None, ["Revenus"], [])
    autre.note.setText("Plumetot")
    assert _soulignes(autre.note) == []


@avec_dictionnaire
def test_ignorer_n_ecrit_rien(fenetre):
    fenetre.note.setText("Visite chez Plumetot")
    menu = fenetre.note.menu_pour(_point_du_mot(fenetre.note, "Plumetot"))
    next(a for a in menu.actions() if a.text().startswith("Ignorer")).trigger()
    assert _soulignes(fenetre.note) == []
    with pytest.raises(FileNotFoundError):
        open(case_note._chemin_mots_perso(), encoding="utf-8")


@avec_dictionnaire
def test_mot_non_retenu_le_dit_en_clair(fenetre, monkeypatch, tmp_path):
    """Fichier impossible à écrire : un message, et le mot reste accepté."""
    dossier = tmp_path / "bloque"
    dossier.mkdir()
    monkeypatch.setattr(case_note, "_correcteur_session", None)
    monkeypatch.setattr(case_note, "_chemin_mots_perso", lambda: str(dossier))
    dlg = TxDialog(None, None, ["Revenus"], [])
    dlg.note.setText("Chez Plumetot")
    messages = []
    monkeypatch.setattr(case_note.QMessageBox, "warning",
                        lambda parent, titre, texte: messages.append(titre))
    menu = dlg.note.menu_pour(_point_du_mot(dlg.note, "Plumetot"))
    next(a for a in menu.actions() if "dictionnaire" in a.text()).trigger()
    assert messages == ["Mot non retenu"]
    assert _soulignes(dlg.note) == []


# --- Sans le module pyspellchecker ----------------------------------------------

def test_sans_le_module_la_case_marche_sans_rien_souligner(qapp, monkeypatch):
    monkeypatch.setattr(orthographe, "_charger_dictionnaire", lambda: None)
    dlg = TxDialog(None, None, ["Revenus"], [])
    dlg.show()
    QTest.keyClicks(dlg.note, "Remboursemnt de la banqe")
    assert dlg.values()["info"] == "Remboursemnt de la banqe"
    assert _soulignes(dlg.note) == []
    menu = dlg.note.menu_pour(_point_du_mot(dlg.note, "banqe"))
    assert not any("dictionnaire" in a.text() for a in menu.actions())
