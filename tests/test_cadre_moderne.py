"""Cadre de la fenêtre (essai de design moderne, décisions de l'auteur du
12-12-2026, avant / après accepté le 13-12-2026).

- Les cinq écrans quittent les onglets pour le bandeau de gauche.
- « Nouvelle opération » et « Importer un relevé » montent en boutons en
  haut de l'écran, à côté de son titre.
- Les outils sont regroupés : « Mes données… » et « Aide… ».
- Le choix du compte passe en haut du bandeau.
- Icônes Lucide (licence ISC) à la place des émojis.
"""
import os
import re
import subprocess
import sys
import uuid
from pathlib import Path

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QPushButton, QScrollArea

from comptesbudget.database import Database

ECRANS = ["Bilan", "Opérations", "Budget", "Catégories", "Prévisionnel"]

# Émojis et pictogrammes : flèches et symboles divers (U+2190 à U+2BFF),
# sélecteur d'émoji, et tout le plan des émojis. « … » et « › » n'en sont pas.
EMOJI = re.compile("[←-⯿️\U0001f000-\U0001faff]")


@pytest.fixture
def db(tmp_path):
    d = Database(str(tmp_path / "cadre.db"))
    d.set_setting("initial_balance", "100")
    d.set_setting("initial_date", "2026-01-01")
    d.insert_tx({"id": str(uuid.uuid4()), "date": "2026-01-02",
                 "date_valeur": "2026-01-02", "libelle": "ESSAI",
                 "libelle_op": "ESSAI", "reference": "", "type": "Carte bancaire",
                 "categorie": "Loisirs", "sous_cat": "", "info": "",
                 "montant": -10.0, "pointee": 0})
    return d


@pytest.fixture
def fenetre(qapp, db):
    from comptesbudget.ui.main_window import MainWindow
    w = MainWindow(db)
    yield w
    w.close()


def _bandeau(w):
    return w.centralWidget().findChild(QScrollArea).widget()


# ── Les écrans dans le bandeau ──────────────────────────────────────────

def test_cinq_ecrans_dans_le_bandeau(fenetre):
    bandeau = _bandeau(fenetre)
    assert [b.text() for b in fenetre.boutons_ecrans] == ECRANS
    for b in fenetre.boutons_ecrans:
        assert bandeau.isAncestorOf(b)
        assert b.isCheckable()
        assert not b.icon().isNull(), b.text()
        assert b.toolTip(), b.text()
    assert fenetre.ecrans.count() == 5
    assert [fenetre.ecrans.widget(i) for i in range(5)] == [
        fenetre.bilan_view, fenetre.ops_view, fenetre.budget_view,
        fenetre.cats_view, fenetre.prev_view]


def test_plus_d_onglets(fenetre):
    from PySide6.QtWidgets import QTabWidget
    assert not hasattr(fenetre, "tabs")
    # Aucune rangée d'onglets dans le cadre (les écrans eux-mêmes n'en ont pas).
    assert fenetre.findChildren(QTabWidget) == []


def test_un_clic_change_d_ecran(fenetre):
    fenetre.boutons_ecrans[2].click()
    assert fenetre.ecrans.currentWidget() is fenetre.budget_view
    assert fenetre.boutons_ecrans[2].isChecked()
    assert sum(b.isChecked() for b in fenetre.boutons_ecrans) == 1


def test_le_bouton_suit_un_changement_venu_du_programme(fenetre):
    """Le Bilan envoie vers le Budget ; l'ouverture peut aller au
    Prévisionnel : le bandeau doit montrer l'écran ouvert."""
    fenetre.bilan_view.goto_budget.emit()
    assert fenetre.ecrans.currentWidget() is fenetre.budget_view
    assert fenetre.boutons_ecrans[2].isChecked()
    fenetre.ecrans.setCurrentWidget(fenetre.prev_view)
    assert fenetre.boutons_ecrans[4].isChecked()


def test_changer_d_ecran_le_rafraichit(fenetre, monkeypatch):
    appels = []
    monkeypatch.setattr(fenetre.cats_view, "refresh", lambda: appels.append(1))
    fenetre.boutons_ecrans[3].click()
    assert appels


def test_ctrl_tab_passe_d_un_ecran_a_l_autre(fenetre):
    """Les onglets de Qt offraient Ctrl+Tab et Ctrl+Maj+Tab : on les garde."""
    def raccourci(touches):
        trouves = [s for s in fenetre.findChildren(QShortcut)
                   if s.key() == QKeySequence(touches)]
        assert len(trouves) == 1, touches
        return trouves[0]
    fenetre.ecrans.setCurrentIndex(4)
    raccourci("Ctrl+Tab").activated.emit()
    assert fenetre.ecrans.currentIndex() == 0          # on fait le tour
    raccourci("Ctrl+Shift+Tab").activated.emit()
    assert fenetre.ecrans.currentIndex() == 4


def test_raccourcis_gardes(fenetre):
    touches = {s.key().toString() for s in fenetre.findChildren(QShortcut)}
    assert {"Ctrl+F", "Ctrl+Q"} <= touches


# ── L'en-tête de l'écran ────────────────────────────────────────────────

def test_titre_et_phrase_suivent_l_ecran(fenetre):
    vus = []
    for i, nom in enumerate(ECRANS):
        fenetre.ecrans.setCurrentIndex(i)
        assert fenetre.titre_ecran.text() == nom
        assert fenetre.phrase_ecran.text()
        assert fenetre.phrase_ecran.text() == fenetre.boutons_ecrans[i].toolTip()
        vus.append(fenetre.phrase_ecran.text())
    assert len(set(vus)) == 5


def test_saisie_et_import_en_haut_de_l_ecran(fenetre, monkeypatch):
    bandeau = _bandeau(fenetre)
    for bouton, texte, methode in (
            (fenetre.btn_nouvelle, "Nouvelle opération", "action_new_tx"),
            (fenetre.btn_importer, "Importer un relevé", "action_import")):
        assert bouton.text() == texte
        assert not bandeau.isAncestorOf(bouton)
        assert fenetre.entete.isAncestorOf(bouton)
        assert not bouton.icon().isNull()
    appels = []
    monkeypatch.setattr(fenetre, "action_new_tx", lambda: appels.append("n"))
    monkeypatch.setattr(fenetre, "action_import", lambda: appels.append("i"))
    fenetre.btn_nouvelle.click()
    fenetre.btn_importer.click()
    assert appels == ["n", "i"]


def test_barre_de_periode_dans_l_en_tete(fenetre):
    assert fenetre.entete.isAncestorOf(fenetre.period_bar)


# ── Le bandeau : compte, outils, pied ───────────────────────────────────

def test_ordre_du_bandeau(fenetre):
    """Les boutons, dans l'ordre où l'écran les montre."""
    bandeau = _bandeau(fenetre)
    textes = [b.text() for b in bandeau.findChildren(QPushButton)]
    assert textes == [
        "Soldes des comptes",
        *ECRANS,
        "Rechercher", "Imprimer…", "Mes données…",
        "Règles auto", "Mes comptes", "Paramètres", "Aide…",
        "À propos", "Quitter"]


def test_choix_du_compte_en_haut_du_bandeau(fenetre, db):
    bandeau = _bandeau(fenetre)
    assert bandeau.isAncestorOf(fenetre.compte_combo)
    assert bandeau.isAncestorOf(fenetre.btn_recap)
    # Au-dessus des écrans.
    assert fenetre.compte_espace.y() < fenetre.boutons_ecrans[0].parentWidget().y() \
        or fenetre.compte_espace.isHidden()
    assert fenetre.compte_espace.isHidden()                 # un seul compte
    db.add_compte("Livret", 0.0, "2026-01-01")
    fenetre.refresh_all()
    assert not fenetre.compte_espace.isHidden()


def _textes(menu):
    return [a.text() for a in menu.actions() if not a.isSeparator()]


def _ouvre(bouton):
    """La liste qu'ouvre un clic sur ce bouton, et qu'elle s'ouvre juste
    sous lui."""
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QMenu
    ouvertes = []
    original = QMenu.popup
    QMenu.popup = lambda self, pos, *a: ouvertes.append((self, pos))
    try:
        bouton.click()
    finally:
        QMenu.popup = original
    assert len(ouvertes) == 1, bouton.text()
    liste, pos = ouvertes[0]
    assert pos == bouton.mapToGlobal(QPoint(0, bouton.height()))
    return liste


def test_les_boutons_a_liste_alignes_sur_les_autres(fenetre):
    """Leur icône commence au même endroit que celle des autres boutons
    (10 px de trop à gauche avec setMenu, vu le 13-12-2026)."""
    for b in (fenetre.btn_imprimer, fenetre.btn_donnees, fenetre.btn_aide):
        assert b.menu() is None, b.text()


def test_menu_mes_donnees(fenetre):
    assert _ouvre(fenetre.btn_donnees) is fenetre.menu_donnees
    assert _textes(fenetre.menu_donnees) == [
        "Sauvegarde externe", "Mettre au propre", "Archiver",
        "Reprendre un fichier"]
    propre = next(a for a in fenetre.menu_donnees.actions()
                  if a.text() == "Mettre au propre")
    assert propre.menu() is fenetre.menu_propre
    assert _textes(fenetre.menu_propre) == [
        "Nettoyer les catégories", "Suggérer des catégories",
        "Ranger les sous-catégories", "Harmoniser les libellés",
        "Chercher les doublons"]


def test_menu_aide(fenetre):
    assert _ouvre(fenetre.btn_aide) is fenetre.menu_aide
    assert _textes(fenetre.menu_aide) == ["Notice", "Votre avis", "Mise à jour"]


def test_menu_imprimer(fenetre):
    assert _ouvre(fenetre.btn_imprimer) is fenetre.menu_imprimer
    assert _textes(fenetre.menu_imprimer) == [
        "Rapport du mois", "Opérations affichées", "Bilan avec graphiques"]


def test_les_menus_ouvrent_les_bons_outils(fenetre, monkeypatch):
    attendus = {
        "Sauvegarde externe": "action_sauvegarde_externe",
        "Archiver": "action_archives",
        "Reprendre un fichier": "action_reprendre_donnees",
        "Notice": "action_notice", "Votre avis": "action_avis",
        "Mise à jour": "action_mise_a_jour",
        "Nettoyer les catégories": "action_clean_cats",
        "Suggérer des catégories": "action_harmonize",
        "Ranger les sous-catégories": "action_sous_categories",
        "Harmoniser les libellés": "action_harmonize_labels",
        "Chercher les doublons": "action_find_duplicates",
        "Rapport du mois": "action_monthly_report",
        "Opérations affichées": "action_imprimer_operations",
        "Bilan avec graphiques": "action_imprimer_bilan"}
    appels = []
    for methode in attendus.values():
        monkeypatch.setattr(fenetre, methode,
                            lambda *a, m=methode: appels.append(m))
    for menu in (fenetre.menu_donnees, fenetre.menu_propre,
                 fenetre.menu_aide, fenetre.menu_imprimer):
        for action in menu.actions():
            if action.text() in attendus:
                action.trigger()
                assert appels[-1] == attendus[action.text()], action.text()
    assert sorted(appels) == sorted(attendus.values())


def test_reprendre_un_fichier_seulement_si_vide(qapp, tmp_path, fenetre):
    from comptesbudget.ui.main_window import MainWindow
    assert not fenetre.act_reprendre.isVisible()      # la base a une opération
    # Rien de saisi, pas même un solde de départ : l'installation n'a
    # jamais servi (Database.est_vide).
    w = MainWindow(Database(str(tmp_path / "vide.db")))
    assert w.act_reprendre.isVisible()
    w.close()


def test_chaque_bouton_du_bandeau_a_son_icone(fenetre):
    for b in _bandeau(fenetre).findChildren(QPushButton):
        if b.text() == "À propos":
            continue                  # petit bouton de texte, dans le pied
        assert not b.icon().isNull(), b.text()


def test_plus_d_emoji_dans_le_cadre(fenetre):
    """Les icônes Lucide remplacent les émojis du cadre : bandeau, en-tête
    et menus."""
    textes = [b.text() for b in _bandeau(fenetre).findChildren(QPushButton)]
    textes += [b.text() for b in fenetre.entete.findChildren(QPushButton)]
    for menu in (fenetre.menu_donnees, fenetre.menu_propre,
                 fenetre.menu_aide, fenetre.menu_imprimer):
        textes += _textes(menu)
    fautifs = [t for t in textes if EMOJI.search(t)]
    assert fautifs == []


# ── Les icônes Lucide ───────────────────────────────────────────────────

RACINE = Path(__file__).resolve().parent.parent


def test_icones_livrees_avec_leur_licence():
    from comptesbudget.ui import icones
    dossier = RACINE / "icones"
    licence = (dossier / "LICENCE-Lucide.txt").read_text(encoding="utf-8")
    assert "ISC License" in licence and "Lucide" in licence
    for nom in icones.NOMS:
        svg = (dossier / f"{nom}.svg").read_text(encoding="utf-8")
        assert svg.lstrip().startswith("<svg"), nom
        # Un simple dessin : ni programme ni lien vers l'extérieur.
        for interdit in ("<script", "href", "<image", "foreignObject"):
            assert interdit not in svg, (nom, interdit)


def test_icone_prend_la_couleur_demandee(qapp):
    from PySide6.QtGui import QColor
    from comptesbudget.ui import icones
    pixmap = icones.icone("plus", "#FF0000", 24).pixmap(24, 24)
    image = pixmap.toImage()
    couleurs = {image.pixelColor(x, y).name()
                for x in range(image.width()) for y in range(image.height())
                if image.pixelColor(x, y).alpha() == 255}
    assert couleurs == {QColor("#FF0000").name()}


def test_icone_inconnue_ne_plante_pas(qapp):
    from comptesbudget.ui import icones
    assert icones.icone("n-existe-pas").isNull()


def test_les_deux_constructions_embarquent_les_icones():
    """Sans --add-data, l'exe n'aurait pas les fichiers : boutons sans icône."""
    bat = (RACINE / "Construire-Exe.bat").read_text(encoding="utf-8",
                                                    errors="replace")
    linux = (RACINE / "outils" / "construire_linux.sh").read_text(
        encoding="utf-8")
    assert '--add-data "%~dp0icones;icones"' in bat
    assert '--add-data "$TRAVAIL/src/icones:icones"' in linux


# ── Largeur : la fenêtre tient en moitié d'écran ────────────────────────

MESURE_LARGEUR = r"""
import os, sys, tempfile
os.environ["QT_QPA_PLATFORM"] = "windows"      # vraies polices
sys.path.insert(0, sys.argv[1])
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication
app = QApplication([])
from comptesbudget.app import appliquer_theme
appliquer_theme(app)
from comptesbudget.database import Database
from comptesbudget.ui.main_window import MainWindow
MainWindow._premier_lancement = lambda self: None
db = Database(os.path.join(tempfile.mkdtemp(), "l.db"))
db.set_setting("initial_balance", "0")
db.add_compte("Livret", 0.0, "2026-01-01")      # le choix du compte paraît
f = MainWindow(db)
f.setAttribute(Qt.WA_DontShowOnScreen, True)
f.resize(1280, 800)
f.show()
app.processEvents()
print(f.minimumSizeHint().width(), f.bandeau.sizeHint().height())
"""


@pytest.mark.skipif(sys.platform != "win32",
                    reason="mesure faite avec les polices de Windows")
def test_tient_en_moitie_d_ecran(tmp_path):
    """Fenêtre de 1 280 px (moitié d'un écran de 2 560 px) : rien ne doit
    imposer davantage. Mesuré avec les vraies polices (celles du mode de
    test sont environ 1,56 fois plus larges). Le bandeau, lui, doit tenir
    sans défiler sur un portable 1366 × 768 (~689 px utiles)."""
    script = tmp_path / "mesure.py"
    script.write_text(MESURE_LARGEUR, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "QT_QPA_PLATFORM"}
    sortie = subprocess.run(
        [sys.executable, str(script), str(RACINE)], env=env,
        capture_output=True, text=True, timeout=120)
    assert sortie.returncode == 0, sortie.stderr
    largeur, hauteur_bandeau = map(int, sortie.stdout.split()[-2:])
    assert largeur <= 1280, f"largeur minimale : {largeur} px"
    assert hauteur_bandeau <= 689, f"bandeau : {hauteur_bandeau} px"


def _contraste(a: str, b: str) -> float:
    """Rapport de contraste entre deux couleurs « #RRGGBB » (règle WCAG)."""
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


@pytest.mark.parametrize("theme", ["CLAIR", "SOMBRE"])
def test_le_trait_des_cartes_se_voit_sur_le_fond(theme):
    """Charte : le trait d'une carte tient au moins 1,4 pour 1 sur le fond
    de la page, pour qu'on voie où elle s'arrête. Le trait de l'essai était
    trop pâle (1,15 en clair, 1,36 en sombre) : foncé le 13-12-2026, à la
    demande de l'auteur."""
    from comptesbudget import theme as module_theme
    t = getattr(module_theme, theme)
    assert _contraste(t["moderne_bord"], t["moderne_fond"]) >= 1.4
