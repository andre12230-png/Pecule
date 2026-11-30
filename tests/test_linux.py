"""Préparation de la version Linux de Pécule (29/10/2026).

Pécule tourne sous Windows ; ces tests vérifient, depuis Windows, ce qui doit
se comporter autrement sous Linux, en faisant croire au code qu'il y tourne
(sys.platform = "linux"). Rien ne change pour Windows : chaque test vérifie
aussi le comportement Windows d'origine.

    py -m pytest tests/test_linux.py
"""
from __future__ import annotations

import errno
import os
import sys

from comptesbudget import constants
from comptesbudget.erreurs import erreur_en_clair


# --- Dossier des données ---------------------------------------------------

def _sans_base_portable(monkeypatch, tmp_path):
    """Programme rangé dans un dossier vide : pas de comptes.db « portable »
    à côté de lui, donc les données vont dans le dossier de l'utilisateur."""
    programme = tmp_path / "programme"
    programme.mkdir()
    monkeypatch.setattr(constants, "_app_dir", lambda: str(programme))


def test_linux_donnees_dans_le_dossier_habituel(monkeypatch, tmp_path):
    """Sous Linux, l'endroit habituel est ~/.local/share (ou $XDG_DATA_HOME),
    pas un dossier « Pecule » posé au milieu du dossier personnel."""
    _sans_base_portable(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "share"))
    assert constants._data_dir() == os.path.join(str(tmp_path / "share"),
                                                 "Pecule")


def test_linux_sans_xdg_data_home(monkeypatch, tmp_path):
    _sans_base_portable(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    monkeypatch.setattr(os.path, "expanduser",
                        lambda p: p.replace("~", str(tmp_path / "maison")))
    attendu = os.path.join(str(tmp_path / "maison"), ".local", "share",
                           "Pecule")
    assert constants._data_dir() == attendu


def test_windows_inchange(monkeypatch, tmp_path):
    """Sous Windows, toujours %LOCALAPPDATA%\\Pecule : les bases existantes
    restent trouvées."""
    _sans_base_portable(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    assert constants._data_dir() == os.path.join(str(tmp_path / "local"),
                                                 "Pecule")


# --- Noms de fichiers dans les messages d'erreur ---------------------------

def test_nom_de_fichier_a_la_linux():
    texte = erreur_en_clair(FileNotFoundError(
        errno.ENOENT, "No such file or directory", "/home/x/export.xlsx"))
    assert "« export.xlsx » introuvable" in texte


def test_nom_de_fichier_a_la_windows_sous_linux(monkeypatch):
    """Sous Linux, Path("C:\\x\\export.xlsx").name renvoie le chemin entier :
    l'antislash n'y est pas un séparateur. Le message doit quand même ne
    nommer que le fichier."""
    from comptesbudget import erreurs
    assert erreurs._nom_de_fichier(r"C:\x\export.xlsx") == "export.xlsx"
    assert erreurs._nom_de_fichier("/home/x/export.xlsx") == "export.xlsx"


# --- Bouton « Mise à jour » ------------------------------------------------

def test_mise_a_jour_propose_l_appimage_sous_linux(qapp, monkeypatch):
    from comptesbudget.ui.mise_a_jour import MiseAJourDialog
    monkeypatch.setattr(sys, "platform", "linux")
    fenetre = MiseAJourDialog()
    assert "AppImage" in fenetre.btn_installeur.text()
    assert fenetre.adresse_installeur == constants.APPIMAGE_URL
    assert "installeur" not in fenetre.btn_installeur.text()


def test_mise_a_jour_inchangee_sous_windows(qapp, monkeypatch):
    from comptesbudget.ui.mise_a_jour import MiseAJourDialog
    monkeypatch.setattr(sys, "platform", "win32")
    fenetre = MiseAJourDialog()
    assert fenetre.btn_installeur.text() == "⬇ Télécharger l'installeur"
    assert fenetre.adresse_installeur == constants.INSTALLEUR_URL


# --- Montants et dates à la française ---------------------------------------

def test_montants_a_la_francaise_quelle_que_soit_la_langue(qapp):
    """Essai sous Linux du 29/10/2026 : un système réglé en anglais, ou en
    langue « C » (cas de WSL), faisait écrire « 1,850.00 » dans les cases de
    montant. Pécule impose le français au démarrage."""
    from PySide6.QtCore import QLocale
    from comptesbudget.app import imposer_format_francais
    QLocale.setDefault(QLocale(QLocale.English, QLocale.UnitedStates))
    try:
        imposer_format_francais()
        assert QLocale().language() == QLocale.French
        assert QLocale().decimalPoint() == ","
    finally:
        QLocale.setDefault(QLocale(QLocale.French, QLocale.France))


def test_un_seul_nom_pour_l_appimage():
    """Version Linux proposée au téléchargement (06-11-2026) : le bouton
    Mise à jour, le site, le README et le script de construction doivent
    tous parler du même fichier, sinon le lien de téléchargement mène à
    une page d'erreur. La source du nom est APPIMAGE_URL.

    14-11-2026 : la version Linux est reportée après la sortie du 01-12
    (décision de l'auteur) ; le site et le README n'en parlent plus. Le
    test ne demande donc plus le lien, mais vérifie que tout lien vers un
    fichier .AppImage, s'il revient, porte bien ce nom.

    30-11-2026 : rétablie le 19-11, la version Linux est de nouveau retirée
    de la sortie du 01-12 (décision de l'auteur)."""
    import re
    from pathlib import Path
    racine = Path(__file__).resolve().parent.parent
    nom = constants.APPIMAGE_URL.rsplit("/", 1)[-1]
    assert nom == "Pecule-x86_64.AppImage"
    site = (racine / "docs" / "index.html").read_text(encoding="utf-8")
    readme = (racine / "README.md").read_text(encoding="utf-8")
    script = (racine / "outils" / "construire_linux.sh").read_text(
        encoding="utf-8")
    for texte in (site, readme):
        for lien in re.findall(r"https://\S+?\.AppImage", texte):
            assert lien == constants.APPIMAGE_URL
    # Le script dépose un exemplaire sous ce nom fixe dans dist-linux/.
    assert '"$SORTIE/' + nom + '"' in script


def test_linux_embarque_les_memes_fichiers_que_windows():
    """19-11-2026 : la 1.42.24 a ajouté le portrait de l'auteur (auteur.png),
    embarqué dans l'exe Windows par Construire-Exe.bat (--add-data), mais
    pas par le script Linux : la fenêtre « À propos de l'auteur » aurait été
    sans portrait dans l'AppImage. Chaque fichier que Windows embarque doit
    l'être aussi sous Linux, et recopié à côté du programme comme l'icône."""
    import re
    from pathlib import Path
    racine = Path(__file__).resolve().parent.parent
    bat = (racine / "Construire-Exe.bat").read_text(encoding="utf-8",
                                                   errors="replace")
    script = (racine / "outils" / "construire_linux.sh").read_text(
        encoding="utf-8")
    fichiers = re.findall(r'--add-data "%~dp0([^;"]+);\."', bat)
    assert "auteur.png" in fichiers and "Budget.ico" in fichiers
    for nom in fichiers:
        assert f'--add-data "$TRAVAIL/src/{nom}:."' in script, nom
        assert f'cp "$TRAVAIL/src/{nom}" "$TRAVAIL/dist/Pecule/{nom}"' in script, nom


def test_mise_a_jour_texte_entier_apres_le_clic(qapp, monkeypatch):
    """Vu à l'écran (19-11-2026) : après le clic, le message vert apparaissait
    mais la fenêtre ne grandissait pas, et la fin du texte était coupée."""
    from PySide6.QtGui import QDesktopServices
    from comptesbudget.ui.mise_a_jour import MiseAJourDialog
    monkeypatch.setattr(QDesktopServices, "openUrl",
                        staticmethod(lambda url: True))
    fenetre = MiseAJourDialog()
    fenetre.show()
    qapp.processEvents()
    fenetre.btn_nouveautes.click()
    qapp.processEvents()
    assert fenetre.height() >= fenetre.sizeHint().height()
    fenetre.close()
