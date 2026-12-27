"""Fenêtre principale de l'application."""

import os
import shutil
import sqlite3
from datetime import date

from PySide6.QtCore import QPoint, QSize, QStandardPaths, Qt, QTimer
from PySide6.QtGui import (
    QIcon, QKeySequence, QPixmap, QShortcut,
)
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QButtonGroup,
    QPushButton, QStatusBar, QDialog, QDialogButtonBox, QMessageBox, QFileDialog,
    QLabel, QComboBox, QScrollArea, QFrame, QMenu,
)

from ..constants import (
    APP_VERSION, fichier_livre,
)
from ..accords import accorde, pluriel
from ..utils import (
    canonical_cat, fmt_euro, fmt_date_fr,
    suggest_category,
)
from ..utils import (BaseAbimee, BaseInaccessible, backup_db,
                     SauvegardeImpossible as SauvegardeDuJourImpossible)
from ..database import Database
from ..erreurs import erreur_en_clair
from ..destinations import avec_extension, destination_refusee
from ..theme import (T, TAILLES, enregistrer_taille, enregistrer_theme,
                     facteur_en_cours, lire_taille, lire_theme,
                     tailles_qui_tiennent)
from ..labels import charger_alias, clean_libelle
from ..csv_import import (
    INVITATION_FORMAT, _decode_csv, diagnostiquer_fichier, import_csv)
from ..garde_doublons import ImportSuspect, importer_sous_garde
from ..ofx_import import import_ofx
from ..qif_import import import_qif, ordre_jour_mois_devine
from ..sync import (
    merge_remote_into_db, read_sync_file, verifier_export, write_sync_file,
)

from .widgets import (PeriodBar, chemin_lisible, confirmer, demander_montant,
                      dossier_par_defaut, dossier_retenu, retenir_dossier)
from .habillage import fleches
from .icones import icone
from .dialogs import SettingsDialog, ComptesDialog, ArchivesDialog
from .assistants import (
    DuplicatesDialog, HarmonizeDialog, HarmonizeLabelsDialog,
    NettoyageCategoriesDialog,
)
from .impression import ApercuBilan, ApercuOperations
from .report import MonthlyReportDialog
from .search import GlobalSearchDialog
from .views.operations import OperationsView
from .views.bilan import BilanView
from .views.budget import BudgetView
from .views.categories import CategoriesView
from .views.subcategories import SubcategoriesView
from .views.previsionnel import PrevisionnelView
from .views.rules_view import RulesView
from .views.notice import NoticeView
from .avis import AvisDialog, noter_premiere_utilisation, doit_inviter, inviter
from .echeances_ouverture import doit_proposer, proposer_echeances
from .recapitulatif import RecapComptesDialog
from .mise_a_jour import MiseAJourDialog

# Nombre de lignes écartées citées dans le message lui-même ; toutes sont
# dans le détail (audit du 04-11-2026, U04).
REJETS_DANS_LE_MESSAGE = 5


def texte_milliers(milliers: list) -> str:
    """Paragraphe du compte rendu sur les montants lus comme des milliers
    (« 1,250 » → 1 250 €). `milliers` : liste de (fichier, description).
    Ces lignes sont importées ; on demande seulement de les vérifier
    (analyse critique du 25-11-2026)."""
    if not milliers:
        return ""
    n = len(milliers)
    lignes = [f"  • {d}" for _f, d in milliers[:REJETS_DANS_LE_MESSAGE]]
    reste = n - REJETS_DANS_LE_MESSAGE
    if reste > 0:
        lignes.append(f"  • … et {pluriel(reste, 'autre', 'autres')}.")
    return (f"⚠ {pluriel(n, 'montant', 'montants')} à trois chiffres après "
            f"la virgule {accorde(n, 'a été lu', 'ont été lus')} comme des "
            "milliers (« 1,250 » compte pour 1 250 €) :\n"
            + "\n".join(lignes)
            + "\nVérifiez-les dans le relevé. S'il s'agissait de centimes, "
            "corrigez le montant de l'opération.")


def texte_rejets(rejets: list) -> tuple[str, str]:
    """(résumé, détail) des lignes écartées d'un import, chacune décrite
    telle qu'écrite dans son fichier. `rejets` : liste de (fichier,
    description). Rien n'est envoyé nulle part : c'est un texte à lire."""
    if not rejets:
        return "", ""
    lignes = [f"  • {d}" for _f, d in rejets[:REJETS_DANS_LE_MESSAGE]]
    reste = len(rejets) - REJETS_DANS_LE_MESSAGE
    if reste > 0:
        lignes.append(f"  • … et {pluriel(reste, 'autre', 'autres')} : "
                      "cliquez sur « Afficher les détails… » pour toutes "
                      "les voir et les copier.")
    detail, fichier = [], None
    for f, d in rejets:
        if f != fichier:
            detail.append(f"{f} :")
            fichier = f
        detail.append(f"  {d}")
    return "\n".join(lignes), "\n".join(detail)


def changements_de_nettoyage(lignes: list[dict]) -> list[tuple[dict, str, str]]:
    """« Nettoyer les catégories » : (ligne, ancien nom, nom normalisé) pour
    chaque ligne dont la catégorie a un nom plus ancien ou mal écrit.

    `lignes` est la liste dépliée : les parts d'une opération ventilée sont
    renommées comme les autres opérations."""
    changes = []
    for t in lignes:
        canon = canonical_cat(t.get("categorie", ""))
        if canon and canon != t.get("categorie"):
            changes.append((t, t["categorie"], canon))
    return changes


def suggestions_harmonisation(db) -> list[tuple[dict, str]]:
    """« Suggérer des catégories » : (opération, catégorie suggérée d'après
    le libellé).

    Seulement pour les opérations qui n'ont pas de catégorie : une catégorie
    choisie n'est jamais remise en cause (contrôle du 16-12-2026 : l'outil
    proposait, tout coché, de défaire des centaines de choix). Une catégorie
    masquée par l'utilisateur n'est pas proposée non plus.

    Les opérations ventilées sont laissées de côté : leurs parts ont été
    réparties à la main, et changer la catégorie de l'opération entière
    n'aurait aucun effet visible."""
    ventilees = db.ids_ventilees()
    masquees = set(db.categories_masquees())
    suggestions: list[tuple[dict, str]] = []
    for t in (dict(r) for r in db.list_tx()):
        if (t.get("categorie") not in (None, "", "Non classé")
                or t["id"] in ventilees):
            continue
        suggested = suggest_category(t.get("libelle", ""), t.get("sous_cat", ""),
                                     t.get("montant"))
        if suggested and suggested not in masquees:
            suggestions.append((t, suggested))
    return suggestions


class MainWindow(QMainWindow):
    def __init__(self, db: Database, ecrans_a_la_demande: bool = False):
        """`ecrans_a_la_demande` : seul l'écran affiché est rempli, au
        lancement comme après chaque changement ; les autres le sont quand on
        les ouvre (refresh_current). Voir refresh_all. Pécule démarre ainsi ;
        sans l'option, tout est rempli d'avance (tests, captures)."""
        super().__init__()
        self.db = db
        self._ecrans_a_la_demande = ecrans_a_la_demande
        # Les écrans cachés dont le contenu n'est plus à jour.
        self._perimes = set()
        # Entretien des factures jointes, à l'ouverture, dans cet ordre :
        # 1. une base remise depuis une sauvegarde reprend ses copies rangées
        #    dans la réserve ;
        # 2. les factures dont l'opération a été supprimée (et non annulée)
        #    partent dans la réserve : pas au moment de la suppression, pour
        #    que le bouton « Annuler » puisse tout rendre ;
        # 3. les copies retirées depuis plus de 13 mois environ sont effacées.
        try:
            self.db.remettre_pieces_de_la_reserve()
            self.db.purger_pieces_orphelines()
            self.db.vider_reserve_ancienne()
        except (OSError, sqlite3.Error):
            pass                    # un nettoyage raté ne doit pas bloquer
        self.setWindowTitle(f"Pécule — v{APP_VERSION}")
        self.resize(1280, 800)

        # Icône de la fenêtre (Budget.ico à côté du .py/.exe)
        ico = fichier_livre("Budget.ico")
        if ico:
            self.setWindowIcon(QIcon(ico))

        # Glisser-déposer de fichiers CSV
        self.setAcceptDrops(True)

        # ── Le cadre de la fenêtre (essai de design moderne) ──
        # Décisions de l'auteur du 12-12-2026, avant / après accepté le
        # 13-12-2026 (livrables\design-moderne\cadre\) :
        # - les cinq écrans quittent les onglets pour le bandeau de gauche ;
        # - « Nouvelle opération » et « Importer un relevé » montent en
        #   boutons en haut de l'écran, à côté de son titre ;
        # - les outils se regroupent : « Mes données… » et « Aide… » ;
        # - le choix du compte passe en haut du bandeau ;
        # - icônes Lucide à la place des émojis (module icones.py).
        # Le bandeau doit tenir sans défiler sur un portable 1366 × 768
        # (~689 px utiles, mesuré vraies polices) ; la fenêtre, en moitié
        # d'écran (1 280 px).
        carte, bord = T["moderne_carte"], T["moderne_bord"]
        fond, titre_c = T["moderne_fond"], T["moderne_titre"]
        discret = T["moderne_discret"]
        choisi_fond, choisi_texte = (T["moderne_choisi_fond"],
                                     T["moderne_choisi_texte"])
        survol = T["moderne_survol"]
        bleu, bleu_survol = T["moderne_principal"], T["moderne_principal_survol"]
        blanc = T["moderne_principal_texte"]
        fleche_bas, _ = fleches()

        menu = QWidget()
        menu.setObjectName("bandeau")
        self.bandeau = menu
        # 232 px (212 avant le cadre moderne) : la place de l'icône devant
        # chaque libellé. La fenêtre tient toujours en moitié d'écran
        # (tests/test_cadre_moderne.py).
        menu.setFixedWidth(232)
        mv = QVBoxLayout(menu)
        mv.setContentsMargins(10, 12, 10, 6)
        mv.setSpacing(1)
        # Tout le style du bandeau en un endroit. Les boutons du bandeau
        # portent la propriété « bandeau » : plats, texte gris, fond bleuté
        # quand ils sont enfoncés (l'écran ouvert).
        menu.setStyleSheet(f"""
            QWidget#bandeau {{ background: {carte}; }}
            QLabel {{ color: {discret}; }}
            QLabel#marque {{ color: {T['bleu_nuit']}; font-size: 13pt;
                font-weight: 700; }}
            QLabel#titreSection {{ font-size: 8pt; font-weight: 600;
                letter-spacing: 1px; padding: 10px 10px 3px; }}
            QPushButton[bandeau="true"] {{
                text-align: left; padding: 7px 10px; border: none;
                border-radius: 8px; background: transparent; color: {discret}; }}
            QPushButton[bandeau="true"]:hover {{
                background: {survol}; color: {titre_c}; }}
            QPushButton[bandeau="true"]:checked {{
                background: {choisi_fond}; color: {choisi_texte};
                font-weight: 600; }}
            QPushButton#lienSoldes {{
                text-align: left; border: none; background: transparent;
                color: {choisi_texte}; padding: 3px 4px; font-size: 8pt; }}
            QPushButton#lienSoldes:hover {{ text-decoration: underline; }}
            QWidget#blocCompte QComboBox {{
                background: {carte}; color: {titre_c};
                border: 1px solid {bord}; border-radius: 7px; padding: 4px 8px; }}
            QWidget#blocCompte QComboBox::drop-down {{ border: none; width: 22px; }}
            QWidget#blocCompte QComboBox::down-arrow {{
                image: url("{fleche_bas}"); width: 10px; height: 10px; }}
            QWidget#pied {{ border-top: 1px solid {bord}; }}
            QPushButton[pied="true"] {{
                border: none; background: transparent; color: {discret};
                font-size: 8pt; padding: 2px 5px; border-radius: 5px; }}
            QPushButton[pied="true"]:hover {{ background: {survol}; color: {titre_c}; }}
            QToolTip {{ background: {T['bulle_fond']}; color: {T['bulle_texte']};
                border: 1px solid {T['bulle_cadre']}; padding: 2px; font-size: 9pt; }}
        """)

        def bouton(texte, nom_icone, slot=None, tip="", cochable=False):
            """Bouton du bandeau. Sans « slot », il ouvre seulement le menu
            qu'on lui pose ensuite (setMenu)."""
            b = QPushButton(texte)
            b.setProperty("bandeau", True)
            b.setIcon(icone(nom_icone, discret, 18,
                            couleur_choisie=choisi_texte if cochable else None))
            b.setIconSize(QSize(18, 18))
            b.setCursor(Qt.PointingHandCursor)
            b.setCheckable(cochable)
            b.setAutoDefault(False)
            if tip:
                b.setToolTip(tip)
            if slot is not None:
                b.clicked.connect(slot)
            mv.addWidget(b)
            return b

        def avec_menu(b, liste):
            """Un clic sur le bouton `b` ouvre la liste `liste` juste en
            dessous ; une petite flèche, à droite, dit qu'il en ouvre une.
            Pas de setMenu() : avec lui, Qt réservait à gauche la place de sa
            propre flèche, et l'icône se décalait de 10 px (vu le
            13-12-2026)."""
            b.liste = liste
            b.clicked.connect(
                lambda: liste.popup(b.mapToGlobal(QPoint(0, b.height()))))
            ligne = QHBoxLayout(b)
            ligne.setContentsMargins(0, 0, 10, 0)
            ligne.addStretch()
            fleche = QLabel()
            image = QPixmap(fleche_bas)          # dessinée en 20 × 20
            image.setDevicePixelRatio(2)         # affichée en 10 × 10
            fleche.setPixmap(image)
            fleche.setAttribute(Qt.WA_TransparentForMouseEvents, True)
            ligne.addWidget(fleche)

        def section(titre):
            """Intitulé de groupe, en petites capitales grises."""
            lbl = QLabel(titre.upper())
            lbl.setObjectName("titreSection")
            mv.addWidget(lbl)
            return lbl

        # Le nom de l'appli en tête, avec son logo et son sous-titre.
        logo = QWidget()
        ligne_logo = QHBoxLayout(logo)
        ligne_logo.setContentsMargins(6, 0, 0, 0)
        ligne_logo.setSpacing(9)
        ico = fichier_livre("Budget.ico")
        if ico:
            image_logo = QLabel()
            image_logo.setPixmap(QIcon(ico).pixmap(30, 30))
            ligne_logo.addWidget(image_logo)
        noms = QVBoxLayout()
        noms.setSpacing(0)
        marque = QLabel("Pécule")
        marque.setObjectName("marque")
        noms.addWidget(marque)
        sous_titre = QLabel("Vos comptes et votre budget")
        sous_titre.setStyleSheet("font-size:8pt")
        noms.addWidget(sous_titre)
        ligne_logo.addLayout(noms, 1)
        mv.addWidget(logo)

        # ── Compte affiché ──
        # Le compte choisi commande TOUT l'écran : bilan, opérations, budget,
        # prévisionnel. Il se lit donc en premier, en haut du bandeau, avant
        # les écrans. Le tout disparaît quand il n'y a qu'un seul compte.
        self.compte_espace = QWidget()
        self.compte_espace.setObjectName("blocCompte")
        bloc = QVBoxLayout(self.compte_espace)
        bloc.setContentsMargins(2, 10, 2, 4)
        bloc.setSpacing(2)
        self.compte_label = QLabel("Compte")
        self.compte_label.setStyleSheet("font-size:8pt; padding-left:2px")
        bloc.addWidget(self.compte_label)
        self.compte_combo = QComboBox()
        self.compte_combo.setToolTip(
            "Compte bancaire affiché. Chaque compte a ses propres "
            "opérations, budgets et prévisionnel.")
        self.compte_combo.currentIndexChanged.connect(self.on_compte_changed)
        bloc.addWidget(self.compte_combo)
        # Les soldes de tous les comptes et leur total. Nommé « Soldes des
        # comptes » : « Tous les comptes » laissait croire que l'écran
        # allait réunir tous les comptes (retour d'un utilisateur, 04-12-2026).
        self.btn_recap = QPushButton("Soldes des comptes")
        self.btn_recap.setObjectName("lienSoldes")
        self.btn_recap.setIcon(icone("chart-column", choisi_texte, 14))
        self.btn_recap.setCursor(Qt.PointingHandCursor)
        self.btn_recap.setToolTip(
            "Le solde de chaque compte côte à côte, et leur total "
            "(l'écran, lui, reste sur le compte choisi)")
        self.btn_recap.setAutoDefault(False)
        self.btn_recap.clicked.connect(self.action_recap_comptes)
        bloc.addWidget(self.btn_recap)
        mv.addWidget(self.compte_espace)
        mv.addSpacing(8)

        # ── Les cinq écrans ──
        # Un bouton par écran ; un seul enfoncé à la fois (groupe exclusif).
        # Leur bulle dit ce que l'écran contient : c'est aussi la phrase
        # écrite sous le titre de l'écran (les mots de la Notice, § 3).
        self.ecrans = QStackedWidget()
        self.bilan_view = BilanView(db)
        self.ops_view = OperationsView(db)
        self.budget_view = BudgetView(db)
        self.cats_view = CategoriesView(db)
        self.subs_view = SubcategoriesView(db)
        self.rules_view = RulesView(db)
        self.prev_view = PrevisionnelView(db)
        self.groupe_ecrans = QButtonGroup(self)
        self.groupe_ecrans.setExclusive(True)
        self.boutons_ecrans = []
        for vue, nom, nom_icone, phrase in (
                (self.bilan_view, "Bilan", "house",
                 "Vue d'ensemble de la période : solde, mouvements du mois, "
                 "épargne, et où va votre argent"),
                (self.ops_view, "Opérations", "list",
                 "Toutes vos opérations, à rechercher, pointer, modifier ou "
                 "supprimer"),
                (self.budget_view, "Budget", "target",
                 "Vos dépenses face au budget mensuel de chaque catégorie"),
                (self.cats_view, "Catégories", "tag",
                 "Vos opérations rangées par catégorie, avec leur total"),
                (self.prev_view, "Prévisionnel", "calendar-clock",
                 "Vos opérations récurrentes et les échéances des 12 "
                 "prochains mois")):
            index = self.ecrans.addWidget(vue)
            b = bouton(nom, nom_icone, tip=phrase, cochable=True)
            self.groupe_ecrans.addButton(b, index)
            self.boutons_ecrans.append(b)
        self.boutons_ecrans[0].setChecked(True)
        self.groupe_ecrans.idClicked.connect(self.ecrans.setCurrentIndex)

        section("Outils")
        bouton("Rechercher", "search", self.action_search,
               "Recherche dans tout l'historique (Ctrl+F) : "
               "libellé, note, catégorie, montant, date")
        # Un seul bouton, qui demande quoi imprimer, puis montre un aperçu.
        self.menu_imprimer = QMenu(self)
        self.menu_imprimer.setToolTipsVisible(True)
        for texte, action, aide in (
                ("Rapport du mois", self.action_monthly_report,
                 "Synthèse du mois : revenus, dépenses, budgets, "
                 "plus grosses dépenses"),
                ("Opérations affichées", self.action_imprimer_operations,
                 "La liste de l'écran Opérations, telle qu'elle est "
                 "affichée : période choisie en haut (mois, année ou "
                 "toute la période), filtres (non pointées…) et tri"),
                ("Bilan avec graphiques", self.action_imprimer_bilan,
                 "Le Bilan de la période choisie en haut : tuiles, "
                 "bandeaux, graphiques et listes, sur fond clair")):
            act = self.menu_imprimer.addAction(texte)
            act.setToolTip(aide)
            # Le lambda appelle la méthode au moment du clic (et non celle
            # lue à la construction) : un test peut ainsi la remplacer.
            act.triggered.connect(lambda _=False, a=action.__name__:
                                  getattr(self, a)())
        self.btn_imprimer = bouton(
            "Imprimer…", "printer",
            tip="Imprimer ou enregistrer en PDF le rapport du mois, la liste "
                "des opérations ou le Bilan, après un aperçu")
        avec_menu(self.btn_imprimer, self.menu_imprimer)

        # « Mes données… » : ce qui touche au fichier des comptes. Il réunit
        # l'ancienne section « Mes données » du menu (12-12-2026).
        self.menu_donnees = QMenu(self)
        self.menu_donnees.setToolTipsVisible(True)
        # Les sauvegardes automatiques restent sur le même disque que la
        # base : celle-ci part sur une clé ou un disque externe.
        self._ajouter_action(
            self.menu_donnees, "Sauvegarde externe", "action_sauvegarde_externe",
            "Copie vos données sur une clé USB ou un disque externe, "
            "dans un dossier daté, et vérifie la copie")
        # Les outils de rangement, dans un sous-menu : libellés courts, qui
        # disent ce qu'on obtient (relecture du 30/09/2026).
        self.menu_propre = QMenu("Mettre au propre", self)
        self.menu_propre.setToolTipsVisible(True)
        for texte, action, aide in (
                ("Nettoyer les catégories", "action_clean_cats",
                 "Ramène les catégories venues des banques aux noms de Pécule"),
                ("Suggérer des catégories", "action_harmonize",
                 "Suggère une catégorie d'après le libellé (motifs prédéfinis)"),
                ("Ranger les sous-catégories", "action_sous_categories",
                 "Renommer, fusionner ou vider les sous-catégories "
                 "employées dans vos opérations"),
                ("Harmoniser les libellés", "action_harmonize_labels",
                 "Harmonise majuscules et minuscules, et regroupe les "
                 "variantes des libellés (opérations et récurrences)"),
                ("Chercher les doublons", "action_find_duplicates",
                 "Repère les opérations en double (même date, même montant, "
                 "même libellé) et vous laisse choisir lesquelles supprimer")):
            self._ajouter_action(self.menu_propre, texte, action, aide)
        act_propre = self.menu_donnees.addMenu(self.menu_propre)
        act_propre.setToolTip(
            "Nettoyer les catégories, suggérer des catégories, ranger les "
            "sous-catégories, harmoniser les libellés, chercher les doublons")
        self._ajouter_action(
            self.menu_donnees, "Archiver", "action_archives",
            "Met de côté les opérations anciennes : elles sortent des "
            "listes sans être supprimées")
        # Porte de secours après une mise à jour : sans elle, l'invite du
        # premier lancement est la seule occasion de retrouver son fichier.
        # Visible seulement tant que l'installation est vide (refresh_all).
        self.act_reprendre = self._ajouter_action(
            self.menu_donnees, "Reprendre un fichier", "action_reprendre_donnees",
            "Copie ici le comptes.db d'une ancienne installation. "
            "Possible tant que cette installation est vide.")
        self.btn_donnees = bouton(
            "Mes données…", "database",
            tip="Sauvegarde externe, mise au propre, archivage, reprise "
                "d'un fichier d'une ancienne installation")
        avec_menu(self.btn_donnees, self.menu_donnees)

        section("Réglages")
        bouton("Règles auto", "wand-sparkles", self.action_regles,
               "Les règles qui classent toutes seules les opérations "
               "importées, d'après leur libellé")
        bouton("Mes comptes", "landmark", self.action_comptes,
               "Ajouter, renommer ou supprimer un compte bancaire")
        bouton("Paramètres", "settings", self.action_settings,
               "Solde et date de départ du compte affiché, apparence, "
               "taille du texte, transfert vers une autre installation")
        self.menu_aide = QMenu(self)
        self.menu_aide.setToolTipsVisible(True)
        self._ajouter_action(self.menu_aide, "Notice", "action_notice",
                             "Mode d'emploi et glossaire")
        self._ajouter_action(self.menu_aide, "Votre avis", "action_avis",
                             "Signaler un problème ou proposer une idée "
                             "(questionnaire en ligne, dans votre navigateur)")
        # Infobulle commune aux trois applis (11/10/2026).
        self._ajouter_action(self.menu_aide, "Mise à jour", "action_mise_a_jour",
                             "Voir s'il existe une version plus récente (la "
                             "page s'ouvre dans votre navigateur ; rien n'est "
                             "vérifié automatiquement)")
        self.btn_aide = bouton("Aide…", "circle-question-mark",
                               tip="Notice, votre avis, mise à jour")
        avec_menu(self.btn_aide, self.menu_aide)
        mv.addStretch()

        # La version en pied, utile pour une capture d'écran ou un
        # signalement, avec deux petits boutons sur la même ligne :
        # « À propos » (18/11/2026) et « Quitter » (13/11/2026, demande d'un
        # utilisateur : plus parlant que la croix). « Quitter » passe par
        # close() : mêmes protections que la croix (saisie non enregistrée,
        # sauvegarde à la fermeture).
        pied = QWidget()
        pied.setObjectName("pied")
        pied.setAttribute(Qt.WA_StyledBackground, True)
        ligne_pied = QHBoxLayout(pied)
        ligne_pied.setContentsMargins(4, 6, 0, 0)
        ligne_pied.setSpacing(2)
        version = QLabel(f"v{APP_VERSION}")
        version.setStyleSheet("font-size:8pt")
        ligne_pied.addWidget(version)
        ligne_pied.addStretch()
        self.btn_a_propos = QPushButton("À propos")
        self.btn_quitter = QPushButton("Quitter")
        self.btn_quitter.setIcon(icone("log-out", discret, 13))
        for b, tip, slot in (
                (self.btn_a_propos, "Version, licence, auteur et page du projet",
                 lambda: self.action_a_propos()),
                (self.btn_quitter, "Fermer Pécule (Ctrl+Q)",
                 lambda: self.close())):
            b.setProperty("pied", True)
            b.setCursor(Qt.PointingHandCursor)
            b.setAutoDefault(False)
            b.setToolTip(tip)
            b.clicked.connect(slot)
            ligne_pied.addWidget(b)
        mv.addWidget(pied)

        # Raccourcis : Ctrl+F (recherche), Ctrl+Q (comme « Quitter »).
        sc_search = QShortcut(QKeySequence("Ctrl+F"), self)
        sc_search.activated.connect(self.action_search)
        sc_quitter = QShortcut(QKeySequence("Ctrl+Q"), self)
        sc_quitter.activated.connect(lambda: self.close())
        # Ctrl+Tab et Ctrl+Maj+Tab passent à l'écran suivant ou précédent,
        # comme le faisaient les onglets ; on fait le tour.
        sc_suivant = QShortcut(QKeySequence("Ctrl+Tab"), self)
        sc_suivant.activated.connect(lambda: self._ecran_voisin(+1))
        sc_precedent = QShortcut(self)
        # Avec Maj, Windows envoie « Backtab » au lieu de « Tab » : on
        # écoute les deux écritures.
        sc_precedent.setKeys([QKeySequence("Ctrl+Shift+Tab"),
                              QKeySequence("Ctrl+Shift+Backtab")])
        sc_precedent.activated.connect(lambda: self._ecran_voisin(-1))

        # ── Zone de droite : en-tête de l'écran, puis l'écran ──
        right = QWidget()
        right.setObjectName("zoneDroite")
        right.setAttribute(Qt.WA_StyledBackground, True)
        right.setStyleSheet(f"QWidget#zoneDroite {{ background: {fond}; }}")
        cv = QVBoxLayout(right)
        cv.setContentsMargins(0, 0, 0, 0)
        cv.setSpacing(0)

        # L'en-tête : titre de l'écran et sa phrase, les deux boutons de
        # saisie, puis la barre de période.
        self.entete = QWidget()
        self.entete.setObjectName("enteteEcran")
        self.entete.setAttribute(Qt.WA_StyledBackground, True)
        self.entete.setStyleSheet(f"""
            QWidget#enteteEcran {{ background: {fond}; }}
            QWidget#enteteEcran QLabel {{ color: {discret}; }}
            /* Même nom de parent que la règle du dessus : sans lui, elle
               l'emportait et le titre restait gris (vu le 27-12-2026). */
            QWidget#enteteEcran QLabel#titreEcran {{ color: {titre_c};
                font-size: 15pt; font-weight: 600; }}
            QWidget#enteteEcran QPushButton {{
                background: {carte}; color: {titre_c}; border: 1px solid {bord};
                border-radius: 7px; padding: 5px 10px; }}
            QWidget#enteteEcran QPushButton:hover {{ background: {survol}; }}
            QWidget#enteteEcran QPushButton:disabled {{ color: {discret}; }}
            /* « QWidget#enteteEcran » en tête : sans lui, la règle générale
               des boutons de l'en-tête l'emportait et le bouton restait
               blanc (vu le 13-12-2026). */
            QWidget#enteteEcran QPushButton#btnImporter,
            QWidget#enteteEcran QPushButton#btnNouvelle {{
                padding: 7px 13px; font-weight: 600; border-radius: 8px; }}
            QWidget#enteteEcran QPushButton#btnNouvelle {{
                background: {bleu}; color: {blanc}; border: 1px solid {bleu}; }}
            QWidget#enteteEcran QPushButton#btnNouvelle:hover {{
                background: {bleu_survol}; border: 1px solid {bleu_survol}; }}
            QWidget#enteteEcran QComboBox {{
                background: {carte}; color: {titre_c}; border: 1px solid {bord};
                border-radius: 7px; padding: 4px 8px; }}
            QWidget#enteteEcran QComboBox:disabled {{ color: {discret}; }}
            QWidget#enteteEcran QComboBox::drop-down {{ border: none; width: 22px; }}
            QWidget#enteteEcran QComboBox::down-arrow {{
                image: url("{fleche_bas}"); width: 10px; height: 10px; }}
            QWidget#enteteEcran QCheckBox {{ color: {titre_c}; }}
        """)
        ev = QVBoxLayout(self.entete)
        ev.setContentsMargins(20, 12, 20, 6)
        ev.setSpacing(8)
        ligne_titre = QHBoxLayout()
        ligne_titre.setSpacing(8)
        textes = QVBoxLayout()
        textes.setSpacing(0)
        self.titre_ecran = QLabel()
        self.titre_ecran.setObjectName("titreEcran")
        textes.addWidget(self.titre_ecran)
        self.phrase_ecran = QLabel()
        # Elle passe à la ligne plutôt que d'élargir la fenêtre.
        self.phrase_ecran.setWordWrap(True)
        textes.addWidget(self.phrase_ecran)
        ligne_titre.addLayout(textes, 1)
        self.btn_importer = QPushButton("Importer un relevé")
        self.btn_importer.setObjectName("btnImporter")
        self.btn_importer.setIcon(icone("file-down", titre_c, 16))
        self.btn_importer.setToolTip(
            "Relevé bancaire CSV ou OFX téléchargé chez votre banque, ou "
            "fichier QIF exporté depuis un autre logiciel de comptes "
            "(Money, Quicken…)")
        self.btn_importer.clicked.connect(lambda: self.action_import())
        self.btn_nouvelle = QPushButton("Nouvelle opération")
        self.btn_nouvelle.setObjectName("btnNouvelle")
        self.btn_nouvelle.setIcon(icone("plus", blanc, 16))
        self.btn_nouvelle.setToolTip(
            "Saisir une opération à la main (Insert, dans l'écran Opérations)")
        self.btn_nouvelle.clicked.connect(lambda: self.action_new_tx())
        for b in (self.btn_importer, self.btn_nouvelle):
            b.setIconSize(QSize(16, 16))
            b.setCursor(Qt.PointingHandCursor)
            b.setAutoDefault(False)
            ligne_titre.addWidget(b, 0, Qt.AlignTop)
        ev.addLayout(ligne_titre)
        self.period_bar = PeriodBar()
        self.period_bar.layout().setContentsMargins(0, 0, 0, 0)
        ev.addWidget(self.period_bar)
        cv.addWidget(self.entete)

        # Sous-catégories et Règles auto ne sont pas des écrans : elles
        # servent rarement et s'ouvrent depuis le bandeau, chacune dans sa
        # fenêtre (choix de l'auteur du 01/10/2026). Les fenêtres sont
        # construites une fois pour toutes et rouvertes à la demande.
        self.fenetre_sous_cats = self._fenetre_de_vue(
            self.subs_view, "Sous-catégories")
        self.fenetre_regles = self._fenetre_de_vue(
            self.rules_view, "Règles automatiques")

        cv.addWidget(self.ecrans, 1)
        self._suivre_ecran(0)

        # ── Assemblage : bandeau à gauche, écran à droite ──
        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)
        # Le bandeau défile si la fenêtre est trop courte pour lui (portable
        # 1366 × 768, police « Grande ») ; sur un grand écran, aucune barre
        # n'apparaît. Un trait fin le sépare de l'écran.
        menu_defilant = QScrollArea()
        menu_defilant.setObjectName("bandeauDefilant")
        menu_defilant.setWidget(menu)
        menu_defilant.setWidgetResizable(True)
        menu_defilant.setFrameShape(QFrame.NoFrame)
        menu_defilant.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        menu_defilant.setStyleSheet(
            f"QScrollArea#bandeauDefilant {{ background: {carte}; "
            f"border: none; border-right: 1px solid {bord}; }}")
        menu_defilant.setFixedWidth(menu.width() + 1)

        # Quand la barre de défilement paraît, elle prenait sa place DANS le
        # bandeau, qui était rogné à droite (analyse du 16/10/2026). Le cadre
        # s'élargit donc de la largeur de la barre tant qu'elle est là.
        barre = menu_defilant.verticalScrollBar()

        def ajuster_largeur_du_menu(_minimum, maximum):
            largeur = menu.width() + 1
            if maximum > 0:
                largeur += barre.sizeHint().width()
            menu_defilant.setFixedWidth(largeur)

        barre.rangeChanged.connect(ajuster_largeur_du_menu)
        root.addWidget(menu_defilant)
        root.addWidget(right, 1)
        self.setCentralWidget(central)

        # Signaux
        # La vue Opérations s'est déjà rechargée avant d'envoyer ce signal :
        # inutile de la recharger une seconde fois (audit T08).
        self.ops_view.tx_changed.connect(
            lambda: self.refresh_all(deja_a_jour=self.ops_view))
        self.rules_view.rules_changed.connect(self.refresh_all)
        self.budget_view.budget_changed.connect(self.refresh_all)
        self.cats_view.cat_changed.connect(self.refresh_all)
        self.subs_view.sub_changed.connect(self.refresh_all)
        self.prev_view.changed.connect(self.refresh_all)
        self.bilan_view.goto_budget.connect(
            lambda: self.ecrans.setCurrentWidget(self.budget_view))
        # Le bandeau « solde de départ non renseigné » : Paramètres sur un
        # compte vide, sinon la question du solde au jour du relevé.
        self.bilan_view.goto_parametres.connect(self.regler_solde_depart)
        self.bilan_view.goto_recul_depart.connect(
            lambda: self.proposer_recul_depart(repli_parametres=True))
        # Le bandeau de rappel de sauvegarde externe lance la sauvegarde.
        self.bilan_view.sauvegarde_demandee.connect(
            lambda: self.action_sauvegarde_externe())
        self.ecrans.currentChanged.connect(self._suivre_ecran)
        self.ecrans.currentChanged.connect(self.refresh_current)
        self.period_bar.period_changed.connect(self.on_period_changed)
        self.period_bar.date_mode_changed.connect(self.on_date_mode_changed)
        self.period_bar.archives_toggled.connect(self.on_archives_toggled)

        # Barre d'état, discrète : elle porte les messages du glisser-déposer
        # et du changement de compte.
        self.setStatusBar(QStatusBar())
        self.statusBar().setStyleSheet(
            f"QStatusBar {{ background:{fond}; color:{discret}; "
            f"border-top:1px solid {bord}; font-size:8pt }} "
            "QStatusBar::item { border:none }")
        self.statusBar().showMessage(f"Base : {self.db.path}")

        # Premier chargement
        self.refresh_all()

        # Départ du compte à rebours de l'invitation « Votre avis ».
        noter_premiere_utilisation(self.db, date.today())

        # Premier lancement : inviter à renseigner le solde de départ. La
        # fenêtre est passée en 2e argument : l'appel meurt avec elle (charte).
        # Sans elle, une fenêtre détruite laissait son invite en attente — ce
        # qui a bloqué la suite de tests le 30/09/2026.
        QTimer.singleShot(0, self, self._premier_lancement)

    def _period_aware_views(self):
        return [self.bilan_view, self.ops_view, self.budget_view, self.cats_view]

    def on_period_changed(self, period: str):
        for w in self._period_aware_views():
            w.period = period
        self.refresh_all()

    def on_date_mode_changed(self, mode: str):
        for w in self._period_aware_views():
            if hasattr(w, "date_mode"):
                w.date_mode = mode
        self.refresh_all()

    def _remplir(self, vue):
        """Recalcule un écran, et retient qu'il est à jour."""
        if vue is self.ops_view:
            vue.reload_from_db()
        else:
            vue.refresh()
        self._perimes.discard(vue)

    def _se_voit(self, vue) -> bool:
        """L'écran est-il sous les yeux ? Les sous-catégories et les règles
        vivent dans leur propre fenêtre, ouverte depuis le bandeau."""
        fenetre = {self.subs_view: self.fenetre_sous_cats,
                   self.rules_view: self.fenetre_regles}.get(vue)
        if fenetre is not None:
            return fenetre.isVisible()
        return self.ecrans.currentWidget() is vue

    def refresh_all(self, deja_a_jour=None):
        """Remet les écrans à jour. `deja_a_jour` : la vue qui vient
        de se recharger elle-même ; elle n'est pas rechargée de nouveau,
        sauf si la période ou le mode de date affichés changent ici.

        Avec `ecrans_a_la_demande`, seul ce qui se voit est recalculé : les
        autres écrans le sont de toute façon à leur ouverture
        (refresh_current), les calculer aussi à chaque clic était du travail
        perdu (audit du 27/12/2026, E3)."""
        # Liste des comptes (et visibilité du sélecteur)
        self._fill_comptes()
        # « Reprendre un fichier » ne sert qu'à une installation encore vide :
        # il disparaît du menu dès qu'il y a quelque chose à perdre.
        self.act_reprendre.setVisible(self.db.est_vide())
        # Case « Voir les archives » : visible s'il y a des archives
        self.period_bar.set_archives_disponibles(self.db.nb_archivees())
        # Périodes disponibles
        txs = [dict(r) for r in self.db.list_tx()]
        self.period_bar.update_periods(txs)
        # Propager la période courante et le mode date
        p = self.period_bar.current_period()
        m = self.period_bar.current_date_mode()
        ops_inchangee = (deja_a_jour is self.ops_view
                         and self.ops_view.period == p
                         and getattr(self.ops_view, "date_mode", m) == m)
        for w in self._period_aware_views():
            w.period = p
            if hasattr(w, "date_mode"):
                w.date_mode = m
        for vue in (self.bilan_view, self.ops_view, self.budget_view,
                    self.cats_view, self.subs_view, self.rules_view,
                    self.prev_view):
            if vue is self.ops_view and ops_inchangee:
                self._perimes.discard(vue)
            elif self._ecrans_a_la_demande and not self._se_voit(vue):
                self._perimes.add(vue)
            else:
                self._remplir(vue)

    # ── Comptes ─────────────────────────────────────────────────────
    def _fill_comptes(self):
        """Remplit la liste déroulante des comptes sans rien recharger.
        Le sélecteur reste caché tant qu'il n'y a qu'un seul compte."""
        comptes = self.db.list_comptes()
        visible = len(comptes) > 1
        for w in (self.compte_espace, self.compte_label, self.compte_combo,
                  self.btn_recap):
            w.setVisible(visible)

        self.compte_combo.blockSignals(True)
        self.compte_combo.clear()
        for r in comptes:
            self.compte_combo.addItem(r["nom"], r["id"])
        idx = self.compte_combo.findData(self.db.compte_id)
        if idx >= 0:
            self.compte_combo.setCurrentIndex(idx)
        self.compte_combo.blockSignals(False)

        titre = f"Pécule — v{APP_VERSION}"
        if visible:
            titre += f" — {self.db.nom_compte()}"
        self.setWindowTitle(titre)

    def on_compte_changed(self):
        """Changement de compte : tout l'écran suit."""
        cid = self.compte_combo.currentData()
        if not cid or cid == self.db.compte_id:
            return
        self.db.set_compte_courant(cid)
        # Les périodes disponibles changent avec le compte : la période
        # affichée est gardée si elle existe dans ce compte (demande d'un
        # utilisateur, 03-12-2026), sinon on repart du mois en cours.
        self.period_bar.garder_si_possible(
            [dict(r) for r in self.db.list_tx()])
        self.refresh_all()
        self.statusBar().showMessage(
            f"Compte affiché : {self.db.nom_compte()}", 5000)

    def on_archives_toggled(self, voir: bool):
        """Affiche ou masque les opérations archivées. Le solde de départ
        suit tout seul : il repart du début quand on montre les archives."""
        self.db.set_voir_archives(voir)
        self.period_bar.reset_selection()
        self.refresh_all()
        self.statusBar().showMessage(
            "Archives affichées" if voir else "Archives masquées", 4000)

    def action_archives(self):
        ArchivesDialog(self.db, self).exec()
        self.period_bar.reset_selection()
        self.refresh_all()

    def action_recap_comptes(self):
        """Récapitulatif de tous les comptes. Un double-clic sur un compte
        l'affiche : la liste déroulante fait le reste (on_compte_changed)."""
        dlg = RecapComptesDialog(self.db, self)
        if dlg.exec() and dlg.compte_choisi:
            idx = self.compte_combo.findData(dlg.compte_choisi)
            if idx >= 0:
                self.compte_combo.setCurrentIndex(idx)

    def action_comptes(self):
        avant = self.db.compte_id
        ComptesDialog(self.db, self).exec()
        if self.db.compte_id != avant:
            self.period_bar.reset_selection()
        self.refresh_all()

    def _raisons_du_selecteur(self, vue):
        """(période, date) : pourquoi l'écran `vue` ignore l'une ou l'autre,
        ou None quand elle sert. La barre se grise en le disant (charte)."""
        periode = {
            self.prev_view: "Le prévisionnel regarde les 12 prochains mois : "
                            "la période n'a pas d'effet sur cet écran.",
        }.get(vue)
        date = None
        if periode:
            date = "Cet écran ne dépend d'aucune date."
        elif vue is self.budget_view:
            date = ("Le Budget compte toujours à la date d'achat : un achat "
                    "par carte reste dans le mois où il a été fait.")
        return periode, date

    def _suivre_ecran(self, idx: int):
        """L'écran ouvert a changé (clic dans le bandeau, raccourci, ou le
        programme lui-même) : son bouton s'enfonce, son titre et sa phrase
        passent dans l'en-tête."""
        bouton = self.boutons_ecrans[idx]
        bouton.setChecked(True)
        self.titre_ecran.setText(bouton.text())
        self.phrase_ecran.setText(bouton.toolTip())

    def _ecran_voisin(self, sens: int):
        """Écran suivant (+1) ou précédent (-1), en faisant le tour."""
        n = self.ecrans.count()
        self.ecrans.setCurrentIndex((self.ecrans.currentIndex() + sens) % n)

    def _ajouter_action(self, menu, texte: str, methode: str, aide: str):
        """Ajoute au menu une ligne qui appelle `methode` au moment du clic
        (et non la méthode lue à la construction : un test peut ainsi la
        remplacer)."""
        act = menu.addAction(texte)
        act.setToolTip(aide)
        act.triggered.connect(lambda _=False: getattr(self, methode)())
        return act

    def refresh_current(self, idx: int):
        w = self.ecrans.widget(idx)
        self.period_bar.griser(*self._raisons_du_selecteur(w))
        self._remplir(w)

    # ── Actions ─────────────────────────────────────────────────────
    def action_new_tx(self):
        self.ecrans.setCurrentWidget(self.ops_view)
        self.ops_view.add_tx()

    # Filtre de la boîte « ouvrir un fichier » pour les relevés bancaires.
    FILTRE_RELEVES = ("Relevés (*.csv *.txt *.ofx *.qfx *.qif);;"
                      "Fichiers CSV (*.csv *.txt);;Fichiers OFX (*.ofx *.qfx);;"
                      "Fichiers QIF (*.qif);;Tous (*.*)")

    def action_import(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Importer un relevé", self._dossier_des_releves(),
            self.FILTRE_RELEVES)
        if not path:
            return
        retenir_dossier("releves", path)
        self._import_files([path])

    @staticmethod
    def _dossier_des_releves() -> str:
        """Le dossier du dernier relevé importé ; la première fois,
        Téléchargements, où la banque dépose ses relevés."""
        return dossier_retenu(
            "releves", dossier_par_defaut(QStandardPaths.DownloadLocation))

    def _importer_quand_meme(self, p: str, alertes: list[str]) -> bool:
        """Un relevé double des saisies à la main : la question est posée une
        fois l'import annulé, jamais transaction ouverte. Non par défaut."""
        exemples = "\n".join(f"  • {a}" for a in alertes[:3])
        return confirmer(
            self, "Importer ce relevé ?",
            f"Dans « {os.path.basename(p)} », "
            f"{pluriel(len(alertes), 'opération ressemble', 'opérations ressemblent')} "
            "à des saisies déjà faites à la main (même montant, à quatre jours "
            "près). Ce relevé recouvre sans doute une période déjà saisie : "
            "l'importer compterait ces dépenses deux fois et fausserait le "
            f"solde.\n\nPar exemple :\n{exemples}\n\nRien n'a été importé pour "
            "l'instant. Le mieux est de télécharger une période plus courte.",
            "Importer quand même", garder="Ne pas importer")

    def _message_compte_rendu(self, titre: str, msg: str, detail: str,
                              avertir: bool) -> None:
        """Le compte rendu d'un import. Avec des lignes écartées, toutes
        sont dans « Afficher les détails… », d'où elles se copient (U04)."""
        if not detail:
            if avertir:
                QMessageBox.warning(self, titre, msg)
            else:
                QMessageBox.information(self, titre, msg)
            return
        boite = QMessageBox(QMessageBox.Warning if avertir
                            else QMessageBox.Information, titre, msg,
                            QMessageBox.Ok, self)
        boite.setDetailedText(detail)
        boite.exec()

    def _import_files(self, paths: list[str]):
        """Importe une liste de relevés (CSV, OFX ou QIF) et résume le résultat."""
        annules = []
        alertes = []
        rejets = []          # (fichier, description) des lignes écartées
        milliers = []        # (fichier, description) des montants lus en milliers
        total_imp = 0
        total_skip = 0
        total_bad = 0
        total_pt = 0
        total_recap = 0
        total_rappr = 0
        errors = []
        for p in paths:
            try:
                # Un fichier = une transaction groupée : import quasi instantané
                # (une seule écriture disque) et tout-ou-rien en cas d'erreur.
                # Le format se reconnaît à l'extension ; les trois imports
                # rendent le même compte rendu.
                lecteur = import_csv
                if p.lower().endswith(".qif"):
                    lecteur = import_qif
                elif p.lower().endswith((".ofx", ".qfx")):
                    lecteur = import_ofx
                try:
                    with self.db.batch():
                        res, doutes = importer_sous_garde(lecteur, p, self.db)
                except ImportSuspect as suspect:
                    if not self._importer_quand_meme(p, suspect.alertes):
                        annules.append(os.path.basename(p))
                        continue
                    with self.db.batch():
                        res, doutes = lecteur(p, self.db), []
                alertes.extend(doutes)
                imp, skip, bad, pt, recap, rappr = res[:6]
                rejets.extend((os.path.basename(p), r)
                              for r in getattr(res, "rejets", ()))
                milliers.extend((os.path.basename(p), m)
                                for m in getattr(res, "milliers", ()))
                total_imp += imp
                total_skip += skip
                total_bad += bad
                total_pt += pt
                total_recap += recap
                total_rappr += rappr
            except Exception as e:
                errors.append(
                    f"{os.path.basename(p)} : {erreur_en_clair(e)}")
        msg = (f"{pluriel(total_imp, 'opération', 'opérations')} "
               f"{accorde(total_imp, 'importée', 'importées')}.\n"
               f"{pluriel(total_skip, 'doublon', 'doublons')} "
               f"{accorde(total_skip, 'ignoré', 'ignorés')}.")
        if total_recap:
            # Pas de pictogramme sur cette ligne : la carte bancaire (U+1F4B3)
            # ne fait pas partie de Segoe UI, la police des boîtes de dialogue,
            # et s'affichait comme un rectangle noir illisible. Les symboles
            # des lignes voisines (✔, ⏳, ⚠), eux, sont bien dans la police.
            # Écarté parce que les achats sont détaillés ailleurs : dans ce
            # relevé, ou dans le relevé de la CARTE, que certaines banques
            # donnent à part. Rien ne permet de le vérifier ici : on le dit.
            msg += (f"\n{pluriel(total_recap, 'récapitulatif', 'récapitulatifs')} "
                    f"de débit différé {accorde(total_recap, 'écarté', 'écartés')} : "
                    f"{accorde(total_recap, 'il totalise', 'ils totalisent')} "
                    "des achats carte qui se "
                    "comptent un par un. Si votre banque les donne dans un "
                    "relevé de carte séparé, importez-le aussi.")
        if total_pt:
            msg += (f"\n✔ {pluriel(total_pt, 'opération', 'opérations')} "
                    f"déjà {accorde(total_pt, 'enregistrée', 'enregistrées')} "
                    f"{accorde(total_pt, 'pointée', 'pointées')} "
                    "automatiquement (confirmées par le relevé).")
        if total_rappr:
            # Échéances prévues ET saisies à la main passées un autre jour
            # (06-11-2026) : « saisie d'avance » couvre les deux.
            msg += (f"\n⏳ {pluriel(total_rappr, 'opération', 'opérations')} "
                    f"{accorde(total_rappr, 'saisie', 'saisies')} d'avance "
                    f"{accorde(total_rappr, 'rattachée', 'rattachées')} à la "
                    "ligne correspondante du relevé (date et montant réels "
                    "repris) — aucun doublon créé.")
        if total_bad:
            msg += (f"\n\n⚠ {pluriel(total_bad, 'ligne', 'lignes')} non "
                    f"{accorde(total_bad, 'importée', 'importées')} : date ou montant illisible.\n"
                    "Vérifiez le fichier, ou saisissez ces opérations à la main.")
            resume = texte_rejets(rejets)[0]
            if resume:
                msg += "\n" + resume
        if milliers:
            msg += "\n\n" + texte_milliers(milliers)
        if alertes:
            msg += "\n\n⚠ À vérifier :\n  • " + "\n  • ".join(alertes)
        for nom in annules:
            msg += f"\n\n⚠ « {nom} » n'a pas été importé : rien n'a changé."
        # Rien du tout n'a été lu : annoncer « 0 opération importée » sans un
        # mot laissait l'utilisateur devant une énigme. On cherche la cause
        # dans le fichier lui-même (séparateur, noms de colonnes, dates).
        # Un fichier annulé, lui, a été lu : ce n'est pas ce cas-là.
        rien_lu = not annules and not any((total_imp, total_skip, total_bad,
                                           total_pt, total_recap, total_rappr))
        # Aucune opération retenue, même si des lignes ont été comptées
        # illisibles : la cause est souvent la même pour toutes (dates
        # « année d'abord », séparateur virgule). On la cherche aussi dans ce
        # cas (audit du 08/10/2026 : seul « date ou montant illisible »).
        rien_retenu = not annules and not any((total_imp, total_skip, total_pt,
                                               total_recap, total_rappr))
        if rien_retenu and not errors:
            for p in paths:
                # Le diagnostic ne vaut que pour un CSV : appliqué à un OFX
                # ou un QIF, il dirait n'importe quoi sur leurs colonnes.
                if not p.lower().endswith((".csv", ".txt")):
                    continue
                cause = diagnostiquer_fichier(p)
                if cause:
                    msg += (f"\n\n⚠ Aucune ligne n'a pu être lue dans "
                            f"« {os.path.basename(p)} ».\n\n{cause}")
        # QIF : l'ordre jour / mois a pu être deviné (audit du 08/10/2026).
        for p in paths:
            if not p.lower().endswith(".qif"):
                continue
            try:
                with open(p, "rb") as f:
                    devine = ordre_jour_mois_devine(_decode_csv(f.read()))
            except OSError:
                devine = False
            if devine:
                msg += (f"\n\n⚠ « {os.path.basename(p)} » : aucune date n'a "
                        "un jour au-delà du 12, l'ordre jour / mois n'a donc "
                        "pas pu être vérifié. Pécule les a lues jour puis "
                        "mois, l'usage français. Si ce fichier vient d'un "
                        "logiciel américain, vérifiez les dates importées.")
        if errors:
            msg += "\n\nErreurs :\n  • " + "\n  • ".join(errors)
        # Un CSV n'a rien donné : sa banque est peut-être inconnue. On invite
        # l'utilisateur à envoyer la ligne des titres (20/10/2026).
        if rien_retenu and any(p.lower().endswith((".csv", ".txt"))
                               for p in paths):
            msg += "\n\n" + INVITATION_FORMAT
        detail = texte_rejets(rejets)[1] if total_bad else ""
        if errors or total_bad or rien_lu or annules:
            self._message_compte_rendu("Import incomplet", msg, detail, True)
        else:
            self._message_compte_rendu("Import terminé", msg, detail, False)
        self.refresh_all()
        if total_imp:
            if self._solde_jamais_donne():
                # Solde jamais donné : on pose la question du premier relevé
                # (le solde au jour de la dernière opération), qui règle
                # seule la date et le solde de départ.
                self._regler_depart_depuis_releve()
            else:
                # Un historique importé après avoir saisi le solde du jour
                # tombe avant la date de départ : on propose de la reculer.
                self.proposer_recul_depart()

    # ── Glisser-déposer de fichiers ─────────────────────────────────
    def _accepted_drop_paths(self, event) -> list[str]:
        if not event.mimeData().hasUrls():
            return []
        out = []
        for url in event.mimeData().urls():
            if not url.isLocalFile():
                continue
            p = url.toLocalFile()
            if p.lower().endswith((".csv", ".txt", ".ofx", ".qfx", ".qif")):
                out.append(p)
        return out

    # Formats souvent déposés par erreur, et ce qu'il faut en faire. Les
    # ignorer en silence donnait l'impression que le glisser-déposer était
    # cassé — or beaucoup de banques ne proposent que l'export Excel.
    CONSEILS_DEPOT = {
        (".xls", ".xlsx", ".xlsm", ".ods"):
            "Un fichier tableur n'est pas un relevé texte : Pécule ne sait "
            "pas le lire.\n\nOuvrez-le dans votre tableur, puis "
            "« Enregistrer sous » en choisissant « CSV (séparateur : "
            "point-virgule) ». Si votre banque propose le CSV ou l'OFX à "
            "l'export, prenez-le directement.",
        (".pdf",):
            "Un relevé PDF ne peut pas être importé : c'est une image de "
            "page, pas un tableau de données.\n\nSur le site de votre "
            "banque, cherchez « exporter » ou « télécharger » vos opérations "
            "au format CSV ou OFX.",
        (".json",):
            "Pour réimporter un export de Pécule (fichier .json), ouvrez "
            "« Paramètres », partie « Avancé », bouton « Fusionner un "
            "export » : "
            "il fusionne vos données au lieu de les remplacer.",
    }

    def _conseil_depot(self, event) -> str:
        """Message d'aide pour un fichier déposé que l'on ne sait pas lire."""
        if not event.mimeData().hasUrls():
            return ""
        for url in event.mimeData().urls():
            nom = url.toLocalFile().lower()
            for extensions, conseil in self.CONSEILS_DEPOT.items():
                if nom.endswith(extensions):
                    return conseil
        return ""

    def dragEnterEvent(self, event):
        if self._accepted_drop_paths(event):
            event.acceptProposedAction()
            self.statusBar().showMessage(
                "📥 Relâchez pour importer vos relevés…")
        elif self._conseil_depot(event):
            # On accepte le dépôt pour pouvoir expliquer le refus.
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if self._accepted_drop_paths(event) or self._conseil_depot(event):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self.statusBar().showMessage(f"Base : {self.db.path}")
        super().dragLeaveEvent(event)

    def dropEvent(self, event):
        paths = self._accepted_drop_paths(event)
        self.statusBar().showMessage(f"Base : {self.db.path}")
        if not paths:
            conseil = self._conseil_depot(event)
            if conseil:
                event.acceptProposedAction()
                QMessageBox.information(self, "Fichier non importable", conseil)
            else:
                event.ignore()
            return
        event.acceptProposedAction()
        self._import_files(paths)

    def action_clean_cats(self):
        changes = changements_de_nettoyage(self.db.list_tx_deplie())
        if not changes:
            QMessageBox.information(self, "Catégories déjà en ordre",
                "Toutes les catégories sont déjà normalisées.")
            return
        # La personne choisit, regroupement par regroupement.
        dlg = NettoyageCategoriesDialog(self, changes)
        if dlg.exec() != QDialog.Accepted:
            return
        choisis = dlg.selected()
        if not choisis:
            return
        with self.db.batch():
            for ligne, _, to in choisis:
                self.db.changer_classement(ligne, {"categorie": to})
        n = len(choisis)
        QMessageBox.information(self, "Catégories nettoyées",
            f"{pluriel(n, 'catégorie', 'catégories')} "
            f"{accorde(n, 'normalisée', 'normalisées')}.")
        self.refresh_all()

    def action_settings(self):
        d = self.db.get_setting("initial_date", "2025-01-01")
        try:
            b = float(self.db.get_setting("initial_balance", "0"))
        except ValueError:
            b = 0.0
        # « Jamais renseigné » n'est pas la même chose qu'un solde de zéro :
        # la colonne solde_initial du compte vaut NULL tant que rien n'a été
        # saisi (cf. le bandeau du Bilan).
        compte = self.db.get_compte()
        jamais_renseigne = compte is None or compte["solde_initial"] is None
        # Compte neuf, sans opération : on propose la date du JOUR, pas le
        # 1er janvier. On y tape le solde lu aujourd'hui à la banque ; daté
        # du 1er janvier, il additionnait ensuite le relevé importé, qu'il
        # contenait déjà (3 800,00 € au lieu de 1 234,56 €, audit du
        # 23/09/2026). Daté du jour, le relevé tombe avant la date de départ
        # et « Reculer la date » calcule le bon solde de départ.
        if jamais_renseigne and self.db.bornes_operations() is None:
            d = date.today().isoformat()
        theme_avant = lire_theme()
        taille_avant = lire_taille()
        dlg = SettingsDialog(
            self, d, b, self.db.nom_compte(), avance=True,
            theme_actuel=theme_avant, taille_actuelle=taille_avant,
            tailles_possibles=tailles_qui_tiennent(
                self.minimumSizeHint().width(),
                self.screen().availableGeometry().width()
                * facteur_en_cours()))
        if dlg.exec() != QDialog.Accepted:
            # Les boutons de la partie « Avancé » ferment la fenêtre AVANT
            # d'agir : une restauration JSON change le solde de départ, que
            # la fenêtre, restée ouverte, réécrirait avec l'ancienne valeur.
            if dlg.action_avancee == "exporter":
                self.action_export()
            elif dlg.action_avancee == "restaurer":
                self.action_import_json()
            return
        nd, nb = dlg.values()
        # L'apparence d'abord : elle ne dépend pas du solde, et la question
        # du solde à zéro ci-dessous peut interrompre la suite.
        theme_choisi = dlg.theme_choisi()
        if theme_choisi != theme_avant:
            self._enregistrer_theme(theme_choisi)
        taille_choisie = dlg.taille_choisie()
        if taille_choisie != taille_avant:
            self._enregistrer_taille(taille_choisie)
        if ((theme_choisi, taille_choisie) != (theme_avant, taille_avant)
                and (nd, nb) == (d, b)):
            return                  # seule l'apparence a changé
        # Valider le formulaire sans y toucher enregistrait 0,00 € — et
        # l'invite du premier lancement ne revenait plus jamais, laissant un
        # solde faux pour toujours. On demande confirmation, une seule fois.
        if jamais_renseigne and abs(nb) < 0.005:
            if not self._confirmer_solde_nul(
                    f"Vous enregistrez un solde de départ de <b>0,00 €</b> "
                    f"au {fmt_date_fr(nd)}."):
                return
        # Le plafond d'encours carte a été retiré le 07/09/2026 : le bandeau
        # du Bilan calcule maintenant ce qui reste d'après les mouvements
        # réels du mois. L'ancienne valeur dort encore dans la table
        # `settings`, inutilisée — rien n'est effacé des données.
        self.db.set_setting("initial_date", nd)
        self.db.set_setting("initial_balance", str(nb))
        QMessageBox.information(
            self, "Solde de départ enregistré",
            f"« {self.db.nom_compte()} » — solde de départ : "
            f"{fmt_euro(nb)} au {fmt_date_fr(nd)}.")
        self.refresh_all()

    def _enregistrer_theme(self, nom: str) -> None:
        """Enregistre le thème choisi dans ⚙️ Paramètres, et le dit — ou dit
        qu'il n'a pas pu l'être : jamais « enregistré » sans l'avoir vérifié."""
        if enregistrer_theme(nom):
            QMessageBox.information(
                self, "Apparence enregistrée",
                f"Pécule s'affichera en thème {nom} au prochain démarrage.")
        else:
            QMessageBox.warning(
                self, "Apparence non enregistrée",
                "Le choix du thème n'a pas pu être enregistré dans les "
                "préférences de Windows. Pécule garde son apparence "
                "actuelle.")

    def _enregistrer_taille(self, nom: str) -> None:
        """Enregistre la taille du texte, comme _enregistrer_theme."""
        if enregistrer_taille(nom):
            QMessageBox.information(
                self, "Taille du texte enregistrée",
                f"Pécule s'affichera en taille « {TAILLES[nom][0]} » au "
                "prochain démarrage.")
        else:
            QMessageBox.warning(
                self, "Taille du texte non enregistrée",
                "Le choix n'a pas pu être enregistré. Pécule garde sa taille "
                "actuelle.")

    def _confirmer_solde_nul(self, phrase: str) -> bool:
        """Un solde de 0,00 € vient le plus souvent d'une validation par
        réflexe, le champ n'ayant pas été rempli. On le fait confirmer :
        True si l'utilisateur maintient ce zéro."""
        # Boutons qui disent l'action (audit du 08/10/2026 : Oui / Non).
        # confirmer() écrit en texte simple : on retire le gras de la phrase.
        phrase = phrase.replace("<b>", "").replace("</b>", "")
        return confirmer(
            self, "Solde de départ à zéro",
            phrase + "\n\n"
            "Ce n'est juste que si votre compte était vide à cette date. "
            "Sinon, le solde affiché par Pécule sera faux de tout ce que "
            "vous aviez en banque.",
            action="Enregistrer 0,00 €", garder="Corriger le solde")

    def _solde_jamais_donne(self) -> bool:
        """Le solde de départ du compte n'a jamais été saisi (NULL), ce qui
        n'est pas la même chose qu'un solde de zéro."""
        compte = self.db.get_compte()
        return compte is None or compte["solde_initial"] is None

    def regler_solde_depart(self):
        """Lien du bandeau « Solde de départ non renseigné ». Compte encore
        vide : Paramètres, avec la date du jour. Opérations déjà là : la
        question du premier relevé. Renvoyer vers Paramètres et le 1er
        janvier faisait taper le solde du jour à une date où il ne valait
        pas (audit du 23/09/2026)."""
        if self.db.bornes_operations() is None:
            self.action_settings()
        else:
            self._regler_depart_depuis_releve()

    def _regler_depart_depuis_releve(self) -> bool:
        """Demande le solde au jour de la dernière opération, et en déduit
        la date et le solde de départ. Renvoie True si c'est réglé ; False
        si la question a été refermée ou le zéro non confirmé — le bandeau
        orange reste alors là pour le rappeler."""
        bornes = self.db.bornes_operations()
        if bornes is None:
            return False
        premiere, derniere, nb = bornes
        solde = self._demander_solde_releve(premiere, derniere, nb)
        if solde is None:
            return False
        # Le champ s'ouvre sur 0 : Entrée par réflexe l'enregistrait, et le
        # bandeau orange disparaissait sur un solde faux.
        if abs(solde) < 0.005 and not self._confirmer_solde_nul(
                f"Vous indiquez un solde de <b>0,00 €</b> au "
                f"{fmt_date_fr(derniere)}."):
            return False
        depart, initial = self.db.depart_depuis_solde(solde, derniere)
        self.refresh_all()
        QMessageBox.information(
            self, "Solde de départ",
            f"C'est réglé : le compte part du {fmt_date_fr(depart)} avec "
            f"{fmt_euro(initial)}, si bien que le Bilan affiche "
            f"{fmt_euro(solde)} au {fmt_date_fr(derniere)}.\n\n"
            "Vous pourrez le modifier à tout moment via « Paramètres ».")
        return True

    def proposer_recul_depart(self, repli_parametres: bool = False) -> bool:
        """Des opérations précèdent la date de départ : proposer de reculer
        la date à la plus ancienne, avec un solde de départ calculé pour que
        le solde d'aujourd'hui ne bouge pas. Appelé après un import, et par
        le lien du bandeau orange du Bilan (`repli_parametres` : s'il n'y a
        rien à proposer — cas des archives —, ouvrir les Paramètres comme
        avant). Renvoie True si la date a été reculée."""
        prop = self.db.proposition_recul_depart()
        if prop is None:
            if repli_parametres:
                self.action_settings()
            return False
        choix = self._demander_recul_depart(prop)
        if choix == "parametres":
            self.action_settings()
            return False
        if choix != "reculer":
            return False
        self.db.reculer_depart(prop)
        self.refresh_all()
        return True

    def _demander_recul_depart(self, prop: dict) -> str:
        """La question posée. Renvoie « reculer », « parametres » ou « rien »."""
        n = prop['nb']
        ops = pluriel(n, "opération", "opérations")
        verbe = accorde(n, "est", "sont")
        adj = accorde(n, "antérieure", "antérieures")
        texte = (
            f"<b>{ops}</b> {verbe} {adj} au "
            f"{fmt_date_fr(prop['ancienne_date'])}, la date de départ du "
            "compte : "
            + ("elle <b>n'entre pas</b>" if n == 1
               else "elles <b>n'entrent pas</b>")
            + " dans le solde.<br><br>"
            "Pécule peut reculer la date de départ au "
            f"<b>{fmt_date_fr(prop['date'])}</b> (la plus ancienne), avec un "
            f"solde de départ de <b>{fmt_euro(prop['solde'])}</b> : ce montant "
            "est calculé pour que <b>le solde d'aujourd'hui reste le "
            "même</b>. "
            + ("Cette opération comptera" if n == 1
               else "Ces opérations compteront")
            + " alors dans le solde de chaque mois passé.")
        k = prop["nb_non_pointees"]
        if k:
            if n == 1:
                texte += ("<br><br>Elle n'est pas pointée : elle restera "
                          "« en attente » tant que vous ne l'aurez pas "
                          "pointée.")
            elif k == 1:
                texte += ("<br><br>1 d'entre elles n'est pas pointée : elle "
                          "restera « en attente » tant que vous ne l'aurez "
                          "pas pointée.")
            else:
                texte += (
                    f"<br><br>{k} d'entre elles ne sont pas pointées : elles "
                    "resteront « en attente » tant que vous ne les aurez pas "
                    "pointées.")
        texte += (
            "<br><br>Choisissez « Reculer la date » si le solde de départ actuel "
            f"({fmt_euro(prop['ancien_solde'])} au "
            f"{fmt_date_fr(prop['ancienne_date'])}) est bien celui de votre "
            "banque.")
        boite = QMessageBox(self)
        boite.setWindowTitle("Date de départ du compte")
        boite.setIcon(QMessageBox.Question)
        boite.setTextFormat(Qt.RichText)
        boite.setText(texte)
        reculer = boite.addButton("Reculer la date", QMessageBox.AcceptRole)
        parametres = boite.addButton("Régler moi-même…", QMessageBox.ActionRole)
        boite.addButton("Laisser tel quel", QMessageBox.RejectRole)
        boite.setDefaultButton(reculer)
        boite.exec()
        if boite.clickedButton() is reculer:
            return "reculer"
        if boite.clickedButton() is parametres:
            return "parametres"
        return "rien"

    def _premier_lancement(self):
        """Ce qui se joue à l'ouverture, dans l'ordre : d'abord retrouver des
        données existantes, ensuite seulement demander le solde de départ —
        un fichier repris apporte le sien."""
        if self._maybe_prompt_reprise_donnees():
            return
        if self._maybe_prompt_initial_setup():
            return
        # Les échéances du mois pas encore enregistrées (une fois par mois).
        if doit_proposer(self.db, date.today()):
            proposer_echeances(self, self.db, date.today())
            return
        # Une seule boîte par ouverture : l'invitation à donner son avis
        # attend un lancement où rien d'autre n'a été demandé.
        if doit_inviter(self.db, date.today()):
            inviter(self, self.db, date.today())

    def _maybe_prompt_reprise_donnees(self) -> bool:
        """Base vide : dire où elle est, et proposer d'y reprendre un fichier.

        C'est le piège de la mise à jour. On télécharge la nouvelle version,
        on la décompresse dans « Téléchargements », on double-clique : comme
        il n'y a pas de comptes.db à côté de ce nouvel exécutable, Pécule
        ouvre une base NEUVE dans le dossier personnel. L'application s'ouvre
        vide et on croit avoir tout perdu, alors que le fichier dort dans
        l'ancien dossier.

        Retourne True si des données ont été reprises."""
        if not self.db.est_vide():
            return False
        boite = QMessageBox(self)
        boite.setWindowTitle("Bienvenue dans Pécule")
        boite.setTextFormat(Qt.RichText)
        boite.setText(
            "Cette installation ne contient <b>aucune donnée</b>.<br><br>"
            # Sans <code> : la police à chasse fixe rallonge le chemin, qui
            # se coupait alors au milieu (« C: » seul sur sa ligne).
            "Vos opérations seront enregistrées dans :<br>"
            f"<b>{self.db.path}</b><br><br>"
            "<b>Si vous utilisiez déjà Pécule</b> — vous venez de le mettre à "
            "jour, ou de changer d'ordinateur — vos données sont dans le "
            "fichier <code>comptes.db</code> de votre ancienne installation. "
            "Reprenez-le : il sera copié ici, et rien ne sera perdu.<br><br>"
            "<b>Si vous découvrez Pécule</b>, commencez par importer un relevé "
            "de votre banque (CSV, OFX ou QIF) : Pécule vous demandera "
            "ensuite le solde de votre compte, et réglera seul la date de "
            "départ.")
        bouton_importer = boite.addButton("Importer mon premier relevé…",
                                          QMessageBox.ActionRole)
        bouton_reprendre = boite.addButton("Reprendre mes données…",
                                           QMessageBox.AcceptRole)
        boite.addButton("Démarrer à neuf", QMessageBox.RejectRole)
        boite.setDefaultButton(bouton_importer)
        boite.exec()
        if boite.clickedButton() is bouton_importer:
            return self.action_premier_releve()
        if boite.clickedButton() is not bouton_reprendre:
            return False
        return self.action_reprendre_donnees()

    def action_premier_releve(self) -> bool:
        """Premier lancement : importer d'abord, donner le solde ensuite.

        Demander le solde de départ AVANT l'import poussait à y mettre le
        solde du jour, daté du jour : tout l'historique importé ensuite
        tombait avant la date de départ et sortait du solde (cas vécu le
        12/09/2026). Ici, une fois le relevé lu, on demande le solde au jour
        de sa dernière opération, et Pécule règle le reste.

        Renvoie True si des opérations ont été importées (l'invite du solde
        de départ n'a alors plus lieu d'être)."""
        path, _ = QFileDialog.getOpenFileName(
            self, "Importer mon premier relevé", self._dossier_des_releves(),
            self.FILTRE_RELEVES)
        if not path:
            return False
        retenir_dossier("releves", path)
        # La question du solde est posée par l'import lui-même, puisque le
        # solde de départ n'a pas encore été donné.
        self._import_files([path])
        # Rien de lu : l'invite habituelle prend le relais.
        return self.db.bornes_operations() is not None

    def _demander_solde_releve(self, premiere: str, derniere: str, nb: int):
        """La question posée après le premier import. Renvoie le montant, ou
        None si l'utilisateur referme la boîte sans répondre."""
        montant, ok = demander_montant(
            self, "Solde de votre compte",
            f"{pluriel(nb, 'opération', 'opérations')} "
            f"{accorde(nb, 'importée', 'importées')}, du {fmt_date_fr(premiere)} "
            f"au {fmt_date_fr(derniere)}.\n\n"
            f"Quel était le solde de votre compte le {fmt_date_fr(derniere)},\n"
            "jour de la dernière opération du relevé ?\n\n"
            "Le site de votre banque l'affiche à côté de chaque opération ;\n"
            "votre relevé mensuel le donne aussi. Pécule en déduira seul\n"
            "la date et le solde de départ.",
            mini=-1_000_000.0)
        return montant if ok else None

    def action_reprendre_donnees(self) -> bool:
        """Copie un comptes.db choisi par l'utilisateur à la place de la base
        courante, puis recharge tout. Ne fait rien si la base a déjà servi."""
        chemin, _ = QFileDialog.getOpenFileName(
            self, "Reprendre un fichier de données Pécule", "",
            "Données Pécule (comptes.db *.db);;Tous (*.*)")
        if not chemin:
            return False
        if os.path.abspath(chemin) == os.path.abspath(self.db.path):
            QMessageBox.information(
                self, "Fichier déjà utilisé",
                "C'est le fichier que Pécule utilise déjà.")
            return False
        erreur = self._verifier_base_pecule(chemin)
        if erreur:
            QMessageBox.warning(self, "Fichier non reconnu", erreur)
            return False
        if not self.db.est_vide():
            # Garde-fou : on ne remplace jamais des données existantes.
            QMessageBox.warning(
                self, "Installation déjà remplie",
                "Cette installation contient déjà des opérations : elles "
                "seraient perdues.\n\nPour fusionner deux fichiers, passez "
                "par « Exporter vers une autre installation » depuis l'autre, "
                "puis « Fusionner un export » ici : tous deux sont dans « ⚙️ "
                "Paramètres », partie « Avancé ».")
            return False
        # La copie se fait d'abord dans un fichier temporaire, à côté de la
        # base, qui n'est mis à sa place qu'une fois vérifié. Copiée
        # directement, une copie interrompue (disque plein, clé retirée)
        # laissait une base à moitié écrite, alors que le message disait
        # « Rien n'a été modifié » (audit du 13/10/2026).
        temporaire = self.db.path + ".reprise.tmp"
        try:
            shutil.copy2(chemin, temporaire)
            defaut = self._verifier_copie(chemin, temporaire)
        except (OSError, sqlite3.Error) as e:
            defaut = f"La copie a échoué :\n{erreur_en_clair(e)}"
        if defaut:
            self._effacer_sans_erreur(temporaire)
            QMessageBox.critical(
                self, "Reprise impossible",
                f"{defaut}\n\nRien n'a été modifié.")
            return False
        try:
            self.db.conn.close()          # Windows refuse d'écraser un fichier ouvert
            # Remplacement d'un seul coup : la base est soit l'ancienne
            # (vide), soit la copie vérifiée, jamais un mélange des deux.
            os.replace(temporaire, self.db.path)
            self.db.rouvrir()
        except (OSError, sqlite3.Error) as e:
            self._effacer_sans_erreur(temporaire)
            self.db.rouvrir()             # on retombe sur la base d'origine
            QMessageBox.critical(
                self, "Reprise impossible",
                f"La copie a échoué :\n{erreur_en_clair(e)}\n\n"
                "Rien n'a été modifié.")
            return False
        # La sauvegarde du jour date d'avant la reprise : c'est celle d'une
        # base vide. Elle est refaite tout de suite (audit du 30/10/2026).
        try:
            backup_db(self.db.path, dossier=os.path.dirname(self.db.path),
                      remplacer=True)
            suite = ("La sauvegarde du jour vient d'être refaite avec ces "
                     "données.")
        except (SauvegardeDuJourImpossible, BaseAbimee, BaseInaccessible):
            suite = ("⚠ La sauvegarde du jour n'a pas pu être refaite : "
                     "faites une « Sauvegarde externe » dès maintenant "
                     "(dans « Mes données… »).")
        charger_alias(self.db.get_alias_libelles())
        self._fill_comptes()
        self.refresh_all()
        n = len(self.db.list_tx())
        QMessageBox.information(
            self, "Données reprises",
            f"Vos données sont reprises : {pluriel(n, 'opération', 'opérations')} sur le compte "
            f"« {self.db.nom_compte()} ».\n\nL'ancien fichier n'a pas été "
            "touché — gardez-le de côté jusqu'à ce que tout vous paraisse "
            f"juste.\n\n{suite}")
        return True

    @classmethod
    def _verifier_copie(cls, original: str, copie: str) -> str:
        """Message d'erreur si la copie n'est pas une base saine et complète,
        sinon ''. Trois contrôles : l'intégrité vue par SQLite, les tables de
        Pécule, et autant d'opérations que dans l'original."""
        incomplete = ("La copie de ce fichier est incomplète ou abîmée "
                      "(disque plein, clé retirée pendant la copie ?).")
        defaut = cls._verifier_base_pecule(copie)
        if defaut:
            return defaut

        def lire(chemin: str, requete: str):
            # Lecture seule : on ne touche à aucun des deux fichiers.
            conn = sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)
            try:
                return conn.execute(requete).fetchone()[0]
            finally:
                conn.close()

        try:
            if lire(copie, "PRAGMA integrity_check") != "ok":
                return incomplete
            compte = "SELECT COUNT(*) FROM transactions"
            if lire(copie, compte) != lire(original, compte):
                return incomplete
        except sqlite3.DatabaseError:
            return incomplete
        return ""

    @staticmethod
    def _effacer_sans_erreur(chemin: str) -> None:
        """Retire un fichier temporaire, sans se plaindre s'il n'existe pas."""
        try:
            os.remove(chemin)
        except OSError:
            pass

    @staticmethod
    def _verifier_base_pecule(chemin: str) -> str:
        """Message d'erreur si ce fichier n'est pas une base Pécule, sinon ''."""
        try:
            # Fermée explicitement : « with » ne ferme pas une connexion
            # sqlite3, et un fichier resté ouvert ne peut plus être déplacé
            # sous Windows (reprise par fichier temporaire, 15/10/2026).
            conn = sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)
            try:
                tables = {r[0] for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'")}
            finally:
                conn.close()
        except sqlite3.Error:
            return ("Ce fichier n'est pas une base de données Pécule "
                    "(il n'a pas pu être ouvert).")
        if not {"transactions", "settings"} <= tables:
            return ("Ce fichier ne ressemble pas à une base Pécule : il n'y "
                    "a ni opérations ni réglages dedans.")
        return ""

    def _maybe_prompt_initial_setup(self):
        """Premier lancement : le solde de départ n'est pas encore renseigné.
        On invite l'utilisateur à le configurer (il reste libre de l'ignorer ;
        l'invite réapparaîtra au prochain lancement tant qu'il est vide).
        Renvoie True si l'invite a été montrée."""
        if self.db.get_setting("initial_balance"):
            return False
        if self.db.bornes_operations() is not None:
            # Un relevé est déjà là (question refermée au premier import) :
            # on la repose, plutôt que d'ouvrir Paramètres sur le 1er
            # janvier, où le solde du jour aurait été faux.
            self._regler_depart_depuis_releve()
            return True
        # Compte encore vide : Paramètres proposera la date du jour.
        QMessageBox.information(
            self, "Bienvenue dans Pécule",
            "Pour bien démarrer, indiquez votre <b>solde de départ</b> : "
            "le solde de votre compte <b>aujourd'hui</b>, tel que votre "
            "banque l'affiche.<br><br>"
            "Si vous importez ensuite un relevé plus ancien, Pécule reculera "
            "la date de départ et recalculera ce solde pour vous.<br><br>"
            "Vous pourrez le modifier à tout moment via le bouton "
            "« Paramètres » du bandeau de gauche.")
        self.action_settings()
        return True

    def action_harmonize(self):
        """Propose une catégorie, d'après le libellé, aux opérations qui n'en
        ont pas (HARMONIZE_RULES)."""
        suggestions = suggestions_harmonisation(self.db)
        if not suggestions:
            QMessageBox.information(self, "Aucune suggestion",
                "Aucune opération sans catégorie n'a un libellé reconnu.")
            return
        dlg = HarmonizeDialog(self, suggestions)
        if dlg.exec() != QDialog.Accepted:
            return
        changes = dlg.selected()
        with self.db.batch():
            for tx_id, new_cat in changes:
                self.db.update_tx(tx_id, {"categorie": new_cat})
        n = len(changes)
        QMessageBox.information(self, "Catégories attribuées",
            f"{pluriel(n, 'opération', 'opérations')} "
            f"{accorde(n, 'classée', 'classées')}.")
        self.refresh_all()

    def action_harmonize_labels(self):
        """Normalise et regroupe les libellés des opérations et des
        récurrences (casse propre, retrait des numéros / références)."""
        txs = [dict(r) for r in self.db.list_tx()]
        recs = [dict(r) for r in self.db.list_recurring()]

        # Agrégation par libellé d'origine → ids concernés (tx + récurrences)
        agg: dict[str, dict] = {}
        for t in txs:
            old = t.get("libelle", "") or ""
            if not old:
                continue
            agg.setdefault(old, {"old": old, "tx_ids": [], "rec_ids": []})
            agg[old]["tx_ids"].append(t["id"])
        for r in recs:
            old = r.get("libelle", "") or ""
            if not old:
                continue
            agg.setdefault(old, {"old": old, "tx_ids": [], "rec_ids": []})
            agg[old]["rec_ids"].append(r["id"])

        rows = []
        for old, d in agg.items():
            new = clean_libelle(old)
            if new == old:
                continue
            d["new"] = new
            d["n"] = len(d["tx_ids"]) + len(d["rec_ids"])
            rows.append(d)

        if not rows:
            QMessageBox.information(self, "Harmoniser les libellés",
                "Tous les libellés sont déjà harmonisés.")
            return

        rows.sort(key=lambda d: (-d["n"], d["old"].lower()))
        dlg = HarmonizeLabelsDialog(self, rows)
        if dlg.exec() != QDialog.Accepted:
            return
        chosen = dlg.selected()
        if not chosen:
            return

        n_tx = n_rec = 0
        with self.db.batch():
            for d in chosen:
                for tx_id in d["tx_ids"]:
                    self.db.update_tx(tx_id, {"libelle": d["new"]})
                    n_tx += 1
                for rec_id in d["rec_ids"]:
                    self.db.update_recurring(rec_id, {"libelle": d["new"]})
                    n_rec += 1
        n_chosen = len(chosen)
        QMessageBox.information(self, "Harmoniser les libellés",
            f"{pluriel(n_chosen, 'libellé', 'libellés')} "
            f"{accorde(n_chosen, 'harmonisé', 'harmonisés')} — "
            f"{pluriel(n_tx, 'opération', 'opérations')} et "
            f"{pluriel(n_rec, 'récurrence', 'récurrences')} mises à jour.")
        self.refresh_all()

    def action_find_duplicates(self):
        txs = [dict(r) for r in self.db.list_tx()]
        seen = {}
        dups = []
        for t in txs:
            key = (t.get("date"), round(t.get("montant", 0), 2),
                   (t.get("libelle") or "")[:20].lower())
            if key in seen:
                dups.append(t)
            else:
                seen[key] = t
        if not dups:
            QMessageBox.information(self, "Aucun doublon", "Aucun doublon détecté.")
            return
        # Vérification ligne par ligne AVANT suppression : deux opérations
        # identiques le même jour peuvent être légitimes (deux achats
        # identiques), la fenêtre permet de les décocher.
        dlg = DuplicatesDialog(self, dups)
        if dlg.exec() != QDialog.Accepted:
            return
        ids = dlg.selected()
        if not ids:
            return
        with self.db.batch():
            for tx_id in ids:
                self.db.delete_tx(tx_id)
        n = len(ids)
        QMessageBox.information(self, "Doublons supprimés",
            f"{pluriel(n, 'opération', 'opérations')} "
            f"{accorde(n, 'supprimée', 'supprimées')}.")
        self.refresh_all()

    def action_export(self):
        """Export JSON COMPLET (via le snapshot de synchronisation) : inclut
        aussi les réglages (solde/date de départ) et les suppressions, pour
        pouvoir être réimporté par « Fusionner un export »."""
        # Proposé dans Documents : un nom sans dossier ouvrait le dossier de
        # lancement de Pécule, parfois C:\Windows\System32 (essai du 09/12/2026).
        documents = QStandardPaths.writableLocation(
            QStandardPaths.DocumentsLocation)
        path, _ = QFileDialog.getSaveFileName(
            self, "Exporter vers une autre installation",
            os.path.join(documents, "comptes_export.json"),
            "Export de Pécule (*.json)")
        if not path:
            return
        # Jamais par-dessus le fichier de comptes (audit du 14/10/2026, A01).
        raison = destination_refusee(path, self.db.path)
        path = avec_extension(path, ".json")
        raison = raison or destination_refusee(path, self.db.path)
        if raison:
            QMessageBox.warning(self, "Export impossible", raison)
            return
        try:
            write_sync_file(self.db, path)
        except OSError as e:
            # Fichier en lecture seule, ouvert ailleurs, clé retirée… : un
            # message en français plutôt qu'un plantage (audit, R02).
            QMessageBox.warning(self, "Export impossible",
                "L'export n'a pas pu être enregistré.\n\n"
                f"{erreur_en_clair(e)}")
            return
        QMessageBox.information(self, "Export terminé",
            f"Données exportées : {chemin_lisible(path)}\n\n"
            "L'export contient opérations, règles, budgets, récurrences, "
            "réglages et factures jointes. Il se réimporte par « ♻️ "
            "Fusionner un export » "
            "(Paramètres, partie « Avancé »).")

    def action_import_json(self):
        """Restaure/fusionne un export JSON : pour chaque enregistrement, la
        version la plus récente gagne (rien de plus récent que le fichier
        n'est écrasé) ; les suppressions plus récentes sont propagées."""
        # Le dossier du dernier export fusionné ; la première fois,
        # Documents, où « Exporter vers une autre installation » l'enregistre.
        path, _ = QFileDialog.getOpenFileName(
            self, "Fusionner un export de Pécule",
            dossier_retenu("exports", dossier_par_defaut(
                QStandardPaths.DocumentsLocation)),
            "Export de Pécule (*.json)")
        if not path:
            return
        retenir_dossier("exports", path)
        data = read_sync_file(path)
        # Vérifié en entier avant d'écrire quoi que ce soit (audit, A02).
        raison = ("Ce fichier n'est pas un export de Pécule." if data is None
                  else verifier_export(
                      data, {c["id"] for c in self.db.list_comptes()}))
        if raison:
            QMessageBox.warning(self, "Fichier non reconnu",
                f"{raison} Choisissez le fichier écrit par « Exporter vers "
                "une autre installation ». Rien n'a été modifié.")
            return
        if not confirmer(
                self, "Fusionner un export",
                "Fusionner ce fichier avec vos données ?\n\n"
                "Pour chaque opération, règle ou récurrence, la version la "
                "plus récente est conservée : une donnée plus récente ici que "
                "dans le fichier est gardée.",
                action="Fusionner"):
            return
        stats = merge_remote_into_db(self.db, data)
        n_app = stats['applied']
        n_del = stats['deleted']
        # « 12 éléments repris » plutôt que « enregistrements appliqués,
        # suppressions propagées » (contrôle des textes du 04/11/2026).
        msg = (f"Fusion terminée : {pluriel(n_app, 'élément', 'éléments')} "
               "repris (opérations, règles, "
               "récurrences…), "
               f"{pluriel(n_del, 'suppression', 'suppressions')} "
               f"{accorde(n_del, 'reportée', 'reportées')}.")
        n_pj = stats.get("pieces_ajoutees", 0)
        if n_pj:
            msg += ("\n\n"
                    f"{pluriel(n_pj, 'facture jointe', 'factures jointes')} "
                    f"{accorde(n_pj, 'ajoutée', 'ajoutées')}.")
        if stats["comptes_retablis"]:
            # Compte absent d'ici (supprimé, ou venu d'une autre
            # installation) : il revient avec tout son contenu.
            n_cpts = len(stats["comptes_retablis"])
            msg += ("\n\n"
                    + ("Compte rétabli avec ses opérations : " if n_cpts == 1
                       else "Comptes rétablis avec leurs opérations : ")
                    + ", ".join(f"« {n} »" for n in stats["comptes_retablis"])
                    + ".")
        # Les correspondances de libellés reçues servent dès maintenant, et
        # non au prochain démarrage (audit du 27/12/2026, E4).
        charger_alias(self.db.get_alias_libelles())
        QMessageBox.information(self, "Fusion terminée", msg)
        self._fill_comptes()
        self.refresh_all()

    def action_monthly_report(self):
        # Le rapport s'ouvre sur la période choisie dans la barre du haut
        MonthlyReportDialog(self, self.db,
                            self.period_bar.current_period()).exec()

    def action_imprimer_operations(self):
        """Aperçu de la liste de l'onglet Opérations, avec ses filtres."""
        # Cette action lit l'écran sans l'ouvrir : le remplir d'abord s'il
        # attendait de l'être.
        if self.ops_view in self._perimes:
            self._remplir(self.ops_view)
        if not self.ops_view.filtered:
            QMessageBox.information(
                self, "Imprimer les opérations",
                # Compte sans aucune opération : importer, pas changer de
                # période (analyse du 16/10/2026).
                "Aucune opération pour l'instant : il n'y a rien à imprimer."
                "\nImportez le relevé téléchargé chez votre banque "
                "(Importer un relevé, en haut de l'écran)."
                if not self.ops_view.transactions else
                "Aucune opération n'est affichée dans l'écran Opérations : "
                "il n'y a rien à imprimer.\nChoisissez une autre période en "
                "haut, ou remettez « Toutes » ou « Tous » dans ses filtres.")
            return
        ApercuOperations(self, self.db, self.ops_view).exec()

    def action_imprimer_bilan(self):
        """Aperçu du Bilan de la période choisie, avec ses graphiques."""
        if self.bilan_view in self._perimes:
            self._remplir(self.bilan_view)
        ApercuBilan(self, self.db, self.bilan_view).exec()

    def action_search(self):
        dlg = GlobalSearchDialog(self, self.db)
        dlg.exec()
        if dlg.changed:
            self.refresh_all()

    def _fenetre_de_vue(self, vue, titre: str) -> QDialog:
        """Fenêtre qui porte une ancienne vue d'onglet, avec « Fermer »."""
        dlg = QDialog(self)
        dlg.setWindowTitle(titre)
        dlg.resize(1000, 640)
        lay = QVBoxLayout(dlg)
        lay.addWidget(vue)
        boutons = QDialogButtonBox(QDialogButtonBox.Close)
        boutons.rejected.connect(dlg.reject)
        lay.addWidget(boutons)
        return dlg

    def action_sous_categories(self):
        self._remplir(self.subs_view)
        self.fenetre_sous_cats.exec()

    def action_regles(self):
        self._remplir(self.rules_view)
        self.fenetre_regles.exec()

    def action_notice(self):
        """Ouvre la notice (mode d'emploi + glossaire) dans une fenêtre.
        Auparavant un onglet ; déplacée dans le menu de gauche."""
        dlg = QDialog(self)
        dlg.setWindowTitle("Notice — mode d'emploi")
        dlg.resize(900, 680)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(NoticeView())
        dlg.exec()

    def action_avis(self):
        """Ouvre la fenêtre « Votre avis » (questionnaire en ligne)."""
        AvisDialog(self).exec()

    def action_a_propos(self):
        """Ouvre la fenêtre « À propos de Pécule »."""
        from .a_propos import AProposDialog
        AProposDialog(self).exec()

    def action_mise_a_jour(self):
        """Ouvre la fenêtre « Mise à jour » : la version installée, et la
        page de la dernière version dans le navigateur, à la demande."""
        MiseAJourDialog(self).exec()

    def action_sauvegarde_externe(self):
        """Copie la base sur une clé USB ou un disque choisi par l'utilisateur.

        D'abord une copie cohérente de la base ouverte (API de sauvegarde de
        SQLite, dans un dossier temporaire), puis sa copie vérifiée sur la
        clé : voir sauvegarde_externe.py. Le dossier choisi est retenu tant
        que Pécule reste ouvert.
        """
        import sqlite3
        import tempfile
        from pathlib import Path

        from .. import constants
        from ..sauvegarde_externe import (
            SauvegardeImpossible, instantane_sqlite, sauvegarder,
        )

        depart = getattr(self, "_destination_sauvegarde", "")
        choisi = QFileDialog.getExistingDirectory(
            self, "Choisissez la clé USB ou le disque où sauvegarder", depart)
        if not choisi:
            return                      # l'utilisateur a renoncé
        base = Path(self.db.path).resolve()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                instant = instantane_sqlite(self.db.conn, Path(tmp) / base.name)
                # Les factures jointes (dossier « pieces ») partent aussi
                # sur la clé : la base seule ne les contient pas.
                cible, copies = sauvegarder(
                    [instant], Path(choisi), base.parent, "Pécule",
                    constants.APP_VERSION,
                    dossiers=[self.db.dossier_pieces()])
        except (SauvegardeImpossible, sqlite3.Error) as e:
            QMessageBox.warning(self, "Sauvegarde impossible",
                                erreur_en_clair(e))
            return
        self._destination_sauvegarde = choisi
        # Retenue pour le bandeau de rappel du Bilan (28/09/2026), puis le
        # bandeau est recalculé : il disparaît aussitôt.
        from datetime import date
        from .views.bilan import CLE_DERNIERE_SAUVEGARDE
        self.db.set_setting(CLE_DERNIERE_SAUVEGARDE, date.today().isoformat())
        self.bilan_view._refresh_sauvegarde_alert()
        liste = "\n".join(f"  • {nom}" for nom in copies)
        QMessageBox.information(
            self, "Sauvegarde terminée",
            f"Vos données ont été copiées et vérifiées dans :\n{cible}\n\n"
            f"{liste}\n\nPour la remettre en service un jour, suivez le "
            "fichier LISEZMOI.txt placé à côté.")
