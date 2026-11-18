"""Fenêtre « À propos de Pécule » (18/11/2026).

Ouverte par le bouton « ℹ️ À propos » de la section Aide du menu de gauche.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QScrollArea

from comptesbudget import constants
from comptesbudget.database import Database


def _fenetre(tmp_path):
    from comptesbudget.ui.main_window import MainWindow

    db = Database(str(tmp_path / "apropos.db"))
    db.set_setting("initial_balance", "0")
    return MainWindow(db)


def _etiquette_version(fenetre):
    menu = fenetre.centralWidget().findChild(QScrollArea).widget()
    trouvees = [l for l in menu.findChildren(QLabel)
                if l.text() == f"v{constants.APP_VERSION}"]
    assert len(trouvees) == 1
    return trouvees[0]


def test_le_dialogue_donne_version_licence_et_depot(qapp):
    from comptesbudget.ui.a_propos import AProposDialog

    texte = AProposDialog().texte_complet()
    assert constants.APP_VERSION in texte
    assert "MIT" in texte
    assert "aucune garantie" in texte
    # Pécule ne se connecte à rien : la fenêtre le rappelle.
    assert "ne se connecte" in texte


def test_le_copyright_reprend_le_fichier_licence(qapp):
    """Une seule source : le nom affiché est celui du fichier LICENSE."""
    from pathlib import Path

    from comptesbudget.ui.a_propos import AProposDialog

    licence = (Path(__file__).resolve().parent.parent / "LICENSE").read_text(
        encoding="utf-8")
    ligne = next(l for l in licence.splitlines() if l.startswith("Copyright"))
    titulaire = ligne.replace("Copyright (c)", "").strip()   # « 2026 pseudo »
    assert titulaire in AProposDialog().texte_complet()


def test_le_bouton_a_propos_du_menu_ouvre_la_fenetre(qapp, tmp_path,
                                                    monkeypatch):
    """Un vrai bouton dans la section Aide (plus lisible qu'un clic sur le
    numéro de version, qui reste un simple texte)."""
    from PySide6.QtWidgets import QPushButton

    from comptesbudget.ui import a_propos

    ouvertures = []
    monkeypatch.setattr(a_propos.AProposDialog, "exec",
                        lambda self: ouvertures.append(self) or 0)
    fenetre = _fenetre(tmp_path)
    menu = fenetre.centralWidget().findChild(QScrollArea).widget()
    boutons = [b for b in menu.findChildren(QPushButton)
               if b.text() == "À propos"]
    assert len(boutons) == 1
    boutons[0].click()
    assert len(ouvertures) == 1


def test_la_version_reste_affichee_sans_etre_un_lien(qapp, tmp_path):
    etiquette = _etiquette_version(_fenetre(tmp_path))
    assert etiquette.cursor().shape() != Qt.PointingHandCursor


# --- Fenêtre « À propos de l'auteur » (18/11/2026) ---------------------

def test_fenetre_auteur_donne_pseudo_departement_et_garantie(qapp):
    from comptesbudget.ui.a_propos import AProposAuteurDialog

    texte = AProposAuteurDialog().texte_complet()
    assert constants.AUTEUR_PSEUDO in texte
    assert "07 Ardèche" in texte       # numéro et département, pas la commune
    assert constants.COPYRIGHT_TITULAIRE in texte
    assert "aucune garantie" in texte


def test_le_bouton_auteur_ouvre_la_fenetre_auteur(qapp, monkeypatch):
    from comptesbudget.ui import a_propos

    ouvertures = []
    monkeypatch.setattr(a_propos.AProposAuteurDialog, "exec",
                        lambda self: ouvertures.append(self) or 0)
    dialogue = a_propos.AProposDialog()
    dialogue.bouton_auteur.click()
    assert len(ouvertures) == 1


def test_la_fenetre_auteur_montre_le_portrait(qapp):
    from comptesbudget.ui.a_propos import AProposAuteurDialog

    fenetre = AProposAuteurDialog()
    assert fenetre.portrait is not None
    assert not fenetre.portrait.pixmap().isNull()


def test_l_icone_est_trouvee_dans_les_donnees_de_l_exe(qapp, tmp_path,
                                                       monkeypatch):
    """Dans un exe PyInstaller, Budget.ico et auteur.png sont rangés dans le
    dossier interne (sys._MEIPASS), pas à côté de l'exe : la fenêtre doit
    les y trouver (défaut vu sur la copie d'essai, 18/11/2026)."""
    import shutil
    import sys
    from pathlib import Path

    from comptesbudget.ui import a_propos

    racine = Path(a_propos.__file__).resolve().parent.parent.parent
    interne = tmp_path / "interne"
    interne.mkdir()
    for nom in ("Budget.ico", "auteur.png"):
        shutil.copy(racine / nom, interne / nom)
    vide = tmp_path / "a_cote_de_l_exe"
    vide.mkdir()
    from comptesbudget import constants
    monkeypatch.setattr(constants, "_app_dir", lambda: str(vide))
    monkeypatch.setattr(sys, "_MEIPASS", str(interne), raising=False)

    fenetre = a_propos.AProposDialog()
    logos = [e for e in fenetre.findChildren(a_propos.QLabel)
             if e.pixmap() is not None and not e.pixmap().isNull()]
    assert len(logos) == 1                       # l'icône de l'appli
    auteur = a_propos.AProposAuteurDialog()
    assert auteur.portrait is not None


def test_le_bouton_du_depot_ouvre_la_page_du_projet(qapp, monkeypatch):
    """Comme dans Recharges VE : un bouton « 🌐 Page du projet sur GitHub »
    à côté de « À propos de l'auteur » et « Fermer » (plus de lien écrit)."""
    from comptesbudget.ui import a_propos

    ouvertes = []
    monkeypatch.setattr(a_propos.QDesktopServices, "openUrl",
                        lambda url: ouvertes.append(url.toString()) or True)
    dialogue = a_propos.AProposDialog()
    assert "Page du projet" in dialogue.bouton_depot.text()
    dialogue.bouton_depot.click()
    assert ouvertes == [constants.DEPOT_URL]
    assert constants.DEPOT_URL not in dialogue.texte_complet()


def test_la_notice_dit_que_la_fenetre_de_l_auteur_montre_le_departement():
    """La ligne « À propos » du tableau du menu décrit tout ce que la
    fenêtre de l'auteur affiche : portrait, pseudo public et département."""
    import re

    from comptesbudget.ui.views import notice

    source = open(notice.__file__, encoding="utf-8").read()
    ligne = re.search(r"<tr><td>À propos</td><td>(.*?)</td></tr>", source).group(1)
    assert "Page du projet sur GitHub" in ligne
    assert "département" in ligne and "portrait" in ligne
