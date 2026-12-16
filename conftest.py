"""Configuration pytest partagée.

Force le backend Qt « offscreen » : les widgets peuvent être construits sans
serveur d'affichage (tests UI exécutables en headless / intégration continue).
La variable doit être posée avant toute création de QApplication."""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest


@pytest.fixture(scope="session")
def qapp():
    """QApplication unique pour toute la session (une seule par processus)."""
    from PySide6.QtWidgets import QApplication
    from comptesbudget.app import imposer_format_francais
    # Comme au démarrage de Pécule (app.main) : montants et dates en français,
    # quelle que soit la langue du système qui lance les tests.
    imposer_format_francais()
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture(autouse=True)
def revenir_au_theme_clair(tmp_path, monkeypatch):
    """Les préférences de Windows (le thème choisi) sont remplacées par un
    fichier temporaire : un test ne lit ni n'écrit jamais celles de
    l'utilisateur. Après chaque test, le thème clair revient : un test qui
    essaie le sombre ne doit pas changer les couleurs des tests suivants."""
    from PySide6.QtCore import QSettings
    from comptesbudget import theme
    fichier = str(tmp_path / "preferences-test.ini")
    monkeypatch.setattr(
        theme, "preferences",
        lambda: QSettings(fichier, QSettings.IniFormat))
    yield
    from comptesbudget.theme import choisir_theme
    choisir_theme("clair")
    # L'habillage des fenêtres secondaires (essai moderne) est posé par
    # appliquer_theme : il ne doit pas rester d'un test à l'autre.
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance()
    if app is not None and app.styleSheet():
        app.setStyleSheet("")


@pytest.fixture(autouse=True)
def dictionnaire_perso_temporaire(tmp_path, monkeypatch):
    """Le dictionnaire personnel du correcteur (mots-perso.txt) est pris dans
    un dossier temporaire : un test ne lit ni n'écrit jamais celui qui est à
    côté de la vraie base. Le correcteur de la séance repart de zéro."""
    from comptesbudget.ui import case_note
    chemin = str(tmp_path / "mots-perso-test.txt")
    monkeypatch.setattr(case_note, "_chemin_mots_perso", lambda: chemin)
    monkeypatch.setattr(case_note, "_correcteur_session", None)


class BoiteModaleDansUnTest(AssertionError):
    """Une boîte qui attend un clic s'est ouverte pendant un test."""


@pytest.fixture(autouse=True)
def aucune_boite_qui_attend_un_clic(monkeypatch):
    """Filet de sécurité : une boîte de dialogue ouverte pour de vrai pendant
    un test attend un clic que personne ne fera, et la suite entière reste
    bloquée sans rien dire (arrivé le 05-11-2026 : la suite figée à 39 %).
    Ici, une telle boîte fait échouer le test tout de suite, avec son texte.
    Un test qui veut répondre à une boîte remplace lui-même `exec` (son
    monkeypatch passe après celui-ci)."""
    from PySide6.QtWidgets import QDialog, QMessageBox

    def refuser(boite, *args, **kwargs):
        texte = boite.text() if isinstance(boite, QMessageBox) else ""
        raise BoiteModaleDansUnTest(
            f"boîte « {boite.windowTitle()} » ouverte pendant le test, "
            f"elle aurait attendu un clic : {texte}")

    monkeypatch.setattr(QMessageBox, "exec", refuser)
    monkeypatch.setattr(QDialog, "exec", refuser)


@pytest.fixture(autouse=True)
def detruire_les_fenetres():
    """Après chaque test, détruit les fenêtres qu'il a laissées ouvertes.

    `close()` les cache sans les libérer : elles restaient en vie toute la
    session, avec leurs appels programmés (charte des applis, section 7 —
    voir aussi detruire() du Photovoltaïque). La destruction passe par
    sendPostedEvents(DeferredDelete), qui ne fait tourner aucun autre
    événement : rien d'autre ne se déclenche au passage."""
    yield
    from PySide6.QtCore import QCoreApplication, QEvent
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance()
    if app is None:
        return
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QAbstractItemView
    for fenetre in app.topLevelWidgets():
        # La liste de suggestion d'une case (QCompleter) est une fenêtre
        # sans parent, mais c'est son QCompleter qui la détruit : la
        # détruire ici aussi la libérait deux fois, et Python s'arrêtait
        # sur « Fatal Python error: Aborted » (16-12-2026).
        if (isinstance(fenetre, QAbstractItemView)
                and fenetre.windowFlags() & Qt.Popup == Qt.Popup):
            continue
        fenetre.close()
        fenetre.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
