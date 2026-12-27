"""Vue Opérations."""

import os
import uuid
from datetime import date
from typing import Optional

from PySide6.QtCore import Qt, Signal, QStandardPaths, QUrl, QPointF, QRectF
from PySide6.QtGui import (
    QKeySequence, QShortcut, QDesktopServices,
    QColor, QIcon, QPainter, QPen, QPixmap,
)
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QComboBox, QTableView, QAbstractItemView,
    QDialog, QMenu, QMessageBox, QFileDialog, QFrame,
)

from ...constants import (
    type_affiche,
)
from ...accords import accorde, pluriel
from ...destinations import avec_extension, destination_refusee
from ... import theme
from ...theme import T
from ...utils import (
    deaccent, fmt_date_fr, fmt_euro, in_period,
)
from ...database import Database
from ...erreurs import erreur_en_clair
from ...export_csv import ecrire_csv_operations
from ...recurring import echeances_decouvertes
from ...recherche import correspond, mots_cherches, remplir_menu_champs

from ...soldes_courants import calculer_soldes_courants, solde_final
from ..flow_layout import FlowLayout
from ..suites_saisie import appliquer_suites
from ..models import (
    PART_ROLE, EtatVide, TxTableModel, charger_en_conservant_le_tri,
    clic_deplie, colonnes_des_operations, reunir_categorie_et_sous_categorie,
)
from ..dialogs import (
    CategorieEnMasseDialog, TxDialog, VentilationDialog, VirementDialog,
    signaler_cote_protege, signaler_parts_ajustees,
)
from ..segments import BoutonsSegmentes
from ..widgets import chemin_lisible, confirmer
from ..dialogs_pieces import RapprocherFacturesDialog
from ..periode_au_choix import PeriodeAuChoixDialog, erreur_periode


def icone_loupe() -> QIcon:
    """Petite loupe dessinée (un rond et son manche), dans le gris discret
    du thème : elle se voit en clair comme en sombre, sans fichier d'image
    à livrer. Posée au début de la case de recherche des Opérations
    (essai de design moderne ; signalée absente par l'auteur le 11-12-2026)."""
    icone = QIcon()
    for cote in (16, 32):          # 32 px pour les écrans agrandis
        image = QPixmap(cote, cote)
        image.fill(Qt.transparent)
        pinceau = QPainter(image)
        pinceau.setRenderHint(QPainter.Antialiasing)
        k = cote / 16
        stylo = QPen(QColor(T["moderne_discret"]), 1.8 * k)
        stylo.setCapStyle(Qt.RoundCap)
        pinceau.setPen(stylo)
        pinceau.setBrush(Qt.NoBrush)
        pinceau.drawEllipse(QRectF(2 * k, 2 * k, 8 * k, 8 * k))
        pinceau.drawLine(QPointF(9.2 * k, 9.2 * k), QPointF(13.5 * k, 13.5 * k))
        pinceau.end()
        icone.addPixmap(image)
    return icone


# Le tri choisi dans la liste, gardé d'un lancement à l'autre avec les autres
# préférences d'affichage (thème, taille du texte) : il ne va pas dans
# comptes.db et ne voyage donc ni dans les exports ni dans les fusions.
CLE_TRI_COLONNE = "operations/tri_colonne"
CLE_TRI_SENS = "operations/tri_sens"


def lire_tri(nombre_de_colonnes: int) -> tuple:
    """(colonne, ordre) enregistrés. Absents ou abîmés : la date de valeur,
    la plus récente en haut."""
    reglages = theme.preferences()
    try:
        colonne = int(reglages.value(CLE_TRI_COLONNE))
    except (TypeError, ValueError):
        colonne = -1
    if not 0 <= colonne < nombre_de_colonnes:
        return TxTableModel.COL_DATE_VALEUR, Qt.DescendingOrder
    croissant = reglages.value(CLE_TRI_SENS) == "croissant"
    return colonne, Qt.AscendingOrder if croissant else Qt.DescendingOrder


def enregistrer_tri(colonne: int, ordre) -> None:
    """Retient le tri à chaque changement (clic sur un en-tête)."""
    reglages = theme.preferences()
    reglages.setValue(CLE_TRI_COLONNE, colonne)
    reglages.setValue(
        CLE_TRI_SENS,
        "croissant" if ordre == Qt.AscendingOrder else "decroissant")


class OperationsView(QWidget):
    tx_changed = Signal()  # émis quand une transaction est ajoutée/modifiée/supprimée

    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.transactions: list[dict] = []
        self.filtered: list[dict] = []
        self.period = "all"        # période de la barre du haut
        self.date_mode = "valeur"  # "operation" ou "valeur"
        # Période au choix (03-12-2026) : (début, fin) en dates ISO, bornes
        # comprises, ou None. Tant qu'elle est posée, elle remplace la
        # période de la barre du haut pour cet onglet seulement. Gardée en
        # mémoire seulement : chaque lancement repart de la barre du haut.
        self.periode_choisie: Optional[tuple] = None

        v = QVBoxLayout(self)
        v.setContentsMargins(8, 8, 8, 8)

        # Haut de l'écran sur trois lignes (essai de design moderne,
        # 11-12-2026) : les boutons d'action et le compteur, puis la
        # recherche sur toute la largeur, puis les filtres. Boutons et
        # filtres sont rangés « en flux » : quand la fenêtre est étroite
        # (moitié d'écran) ils passent à la ligne au lieu d'imposer leur
        # largeur à toute la fenêtre. Voir flow_layout.py.
        barre = QHBoxLayout()
        toolbar = FlowLayout(espacement=6)
        barre.addLayout(toolbar, 1)
        ligne_recherche = QHBoxLayout()
        ligne_recherche.setSpacing(8)
        # Écart de 10 px (14 avant) : à 1280 px de large, les quatre filtres
        # tiennent ainsi sur une seule ligne (11-12-2026).
        filtres = FlowLayout(espacement=10)
        # Pas de bouton « Nouvelle » ici (18-12-2026) : « Nouvelle opération »
        # est déjà en haut de la fenêtre, à côté du titre de l'écran. Le
        # raccourci Insert reste (voir plus bas).

        # Sans objet avec un seul compte : masqué par reload_from_db.
        self.btn_virement = QPushButton("🔁 Virement")
        self.btn_virement.setToolTip(
            "Enregistre un virement entre deux de vos comptes : la sortie et "
            "l'entrée sont créées d'un coup, puis corrigées et supprimées "
            "ensemble.")
        self.btn_virement.clicked.connect(self.ajouter_virement)
        toolbar.addWidget(self.btn_virement)

        self.btn_export = QPushButton("📤 Exporter")
        self.btn_export.setToolTip(
            "Enregistre les opérations affichées (filtres et tri compris) "
            "dans un fichier CSV qui s'ouvre dans Excel ou LibreOffice.")
        self.btn_export.clicked.connect(self.exporter_csv)
        toolbar.addWidget(self.btn_export)

        self.btn_factures = QPushButton("📎 Rapprocher des factures")
        self.btn_factures.setToolTip(
            "Choisissez un dossier de factures (PDF ou images) : Pécule lit la "
            "date et le montant dans le nom de chaque fichier, propose "
            "l'opération qui correspond, et joint celles que vous cochez.")
        self.btn_factures.clicked.connect(self.rapprocher_factures)
        toolbar.addWidget(self.btn_factures)

        self.search = QLineEdit()
        # Texte court, qui tient dans le champ ; le détail est dans
        # l'infobulle. L'ancien (« … date (12/05/2026)… ») était coupé à
        # 1280 px de large (audit du 14/10/2026, A10).
        self.search.setPlaceholderText("Libellé, montant (45,30), date…")
        self.search.setToolTip(
            "Cherche dans le libellé, le montant (45,30) ou la date "
            "(12/05/2026) des opérations affichées.\n"
            "Pour tout l'historique : Rechercher, dans le bandeau de gauche "
            "(Ctrl+F).")
        # Sur sa ligne à elle, le champ prend toute la largeur (il avait
        # 260 px fixes au milieu des filtres). Bords arrondis, comme les
        # cartes ; un trait bleu montre où l'on tape.
        self.search.setStyleSheet(
            f"QLineEdit {{ background: {T['moderne_carte']}; "
            f"color: {T['moderne_titre']}; border: 1px solid {T['moderne_bord']}; "
            f"border-radius: 8px; padding: 5px 10px; }}"
            f"QLineEdit:focus {{ border: 1px solid {T['selection']}; }}")
        # Petite loupe au début de la case, comme sur la maquette : on
        # reconnaît une case de recherche d'un coup d'œil.
        self.loupe = self.search.addAction(icone_loupe(),
                                           QLineEdit.LeadingPosition)
        self.search.textChanged.connect(self.refresh)
        ligne_recherche.addWidget(self.search, 1)

        def ajouter_filtre(texte, controle, ou=filtres):
            """Range une étiquette et sa liste déroulante dans un même bloc :
            la disposition en flux ne peut donc jamais les séparer quand elle
            passe à la ligne."""
            bloc = QWidget()
            ligne = QHBoxLayout(bloc)
            ligne.setContentsMargins(0, 0, 0, 0)
            ligne.setSpacing(6)
            ligne.addWidget(QLabel(texte))
            ligne.addWidget(controle)
            ou.addWidget(bloc)

        # Où chercher (04/11/2026) : « Tout » au départ, comme avant ; ou
        # le libellé seul, ou la note seule.
        self.champ_recherche = QComboBox()
        remplir_menu_champs(self.champ_recherche)
        self.champ_recherche.setToolTip(
            "Où chercher le texte tapé : partout (libellé, note, montant, "
            "date…), dans le libellé seulement, ou dans la note seulement.")
        self.champ_recherche.currentIndexChanged.connect(self.refresh)
        ajouter_filtre("Dans :", self.champ_recherche, ligne_recherche)

        self.cat_filter = QComboBox()
        self.cat_filter.currentTextChanged.connect(self.refresh)
        ajouter_filtre("Catégorie :", self.cat_filter)

        self.optype_filter = QComboBox()
        # 120 px (140 avant) : assez pour « Virement reçu », et la ligne
        # des filtres tient à 1280 px de large.
        self.optype_filter.setMinimumWidth(120)
        self.optype_filter.currentTextChanged.connect(self.refresh)
        ajouter_filtre("Type :", self.optype_filter)

        # Sens et Pointage : tous les choix visibles, un clic suffit
        # (boutons segmentés, essai de design moderne du 11-12-2026).
        self.type_filter = BoutonsSegmentes()
        self.type_filter.addItems(["Tous", "Débit", "Crédit"])
        self.type_filter.currentTextChanged.connect(self.refresh)
        ajouter_filtre("Sens :", self.type_filter)

        self.pt_filter = BoutonsSegmentes()
        self.pt_filter.addItems(
            ["Toutes", "Non pointées", "Pointées", "Échéances prévues"])
        self.pt_filter.currentTextChanged.connect(self.refresh)
        ajouter_filtre("Pointage :", self.pt_filter)

        # Période au choix (demande d'un utilisateur, 24-11-2026) : pour
        # voir d'un coup « du 01/10 à aujourd'hui », à cheval sur plusieurs
        # mois, sans toucher aux autres onglets.
        self.btn_periode = QPushButton("📅 Du … au …")
        self.btn_periode.setToolTip(
            "Affiche les opérations entre deux dates de votre choix, par "
            "exemple du 01/10 à aujourd'hui. Seul cet écran change : le "
            "Bilan, le Budget et les Catégories suivent la barre du haut.")
        self.btn_periode.clicked.connect(self.ouvrir_periode_au_choix)
        # Sur la ligne de la recherche, qui a de la place libre : sur celle
        # des filtres, il renvoyait « Pointage » à la ligne à 1280 px
        # (11-12-2026). Choisir des dates, c'est aussi chercher.
        ligne_recherche.addWidget(self.btn_periode)

        # Compteur à droite, hors du flux des boutons : il reste collé au
        # bord droit, les boutons se replient sous lui si la place manque.
        self.lbl_count = QLabel("0 opération")
        self.lbl_count.setStyleSheet(f"color:{T['moderne_discret']}")
        barre.addWidget(self.lbl_count, 0, Qt.AlignVCenter)

        v.addLayout(barre)
        v.addLayout(ligne_recherche)
        v.addLayout(filtres)

        # Ligne « Période au choix » : bandeau d'information jaune de la
        # charte, bien visible, pour qu'on ne prenne pas cette liste pour
        # celle du mois choisi en haut.
        self.bandeau_periode = QFrame()
        self.bandeau_periode.setObjectName("bandeauPeriode")
        self.bandeau_periode.setStyleSheet(
            f"QFrame#bandeauPeriode {{ background:{T['info_fond']}; "
            f"border:1px solid {T['info_cadre']}; border-radius:4px; }}"
            f"QLabel {{ color:{T['texte']}; }}")
        ligne_periode = QHBoxLayout(self.bandeau_periode)
        ligne_periode.setContentsMargins(10, 4, 6, 4)
        self.lbl_periode = QLabel()
        ligne_periode.addWidget(self.lbl_periode)
        btn_modifier = QPushButton("📅 Changer les dates…")
        btn_modifier.clicked.connect(self.ouvrir_periode_au_choix)
        ligne_periode.addWidget(btn_modifier)
        ligne_periode.addStretch(1)
        self.btn_revenir = QPushButton("✕ Revenir à la barre du haut")
        self.btn_revenir.setToolTip(
            "Quitte la période au choix : l'écran Opérations suit de nouveau "
            "la période choisie dans la barre du haut.")
        self.btn_revenir.clicked.connect(self.revenir_barre_du_haut)
        ligne_periode.addWidget(self.btn_revenir)
        self.bandeau_periode.setVisible(False)
        v.addWidget(self.bandeau_periode)

        # Bandeau « Annuler » après une suppression (28/09/2026). Il reste
        # affiché jusqu'à ce qu'on le ferme, qu'on supprime autre chose ou
        # qu'on change de compte : pas de minuterie qui le ferait disparaître
        # avant qu'on ait eu le temps de le lire.
        self._supprimees: list[dict] = []
        self._compte_suppression = None
        self.bandeau_annuler = QFrame()
        self.bandeau_annuler.setObjectName("bandeauAnnuler")
        # Bandeau d'alerte de la charte, aux formes de l'allure moderne
        # (contrôle du 16-12-2026) : coins de 8 px, bouton blanc à trait fin
        # comme les autres boutons secondaires (il restait crème).
        self.bandeau_annuler.setStyleSheet(
            f"QFrame#bandeauAnnuler {{ background:{T['alerte_fond']}; "
            f"border:1px solid {T['alerte_cadre']}; border-radius:8px; }}"
            f"QLabel {{ color:{T['alerte_texte']}; }}"
            f"QPushButton#btnAnnulerSuppression {{ background:{T['moderne_carte']}; "
            f"color:{T['moderne_titre']}; border:1px solid {T['moderne_bord']}; "
            f"border-radius:7px; padding:4px 12px; }}"
            f"QPushButton#btnAnnulerSuppression:hover {{ "
            f"background:{T['moderne_fond']}; }}"
            f"QPushButton#fermerBandeau {{ background:transparent; border:none; "
            f"color:{T['alerte_texte']}; padding:2px 6px; }}")
        ligne_annuler = QHBoxLayout(self.bandeau_annuler)
        ligne_annuler.setContentsMargins(10, 4, 6, 4)
        self.lbl_annuler = QLabel()
        ligne_annuler.addWidget(self.lbl_annuler)
        self.btn_annuler = QPushButton("↩ Annuler la suppression")
        self.btn_annuler.setObjectName("btnAnnulerSuppression")
        self.btn_annuler.clicked.connect(self.annuler_suppression)
        ligne_annuler.addWidget(self.btn_annuler)
        ligne_annuler.addStretch(1)
        fermer = QPushButton("✕")
        fermer.setObjectName("fermerBandeau")
        fermer.setFlat(True)
        fermer.setToolTip("Fermer ce bandeau (la suppression est gardée)")
        fermer.clicked.connect(self._oublier_suppression)
        ligne_annuler.addWidget(fermer)
        self.bandeau_annuler.setVisible(False)
        v.addWidget(self.bandeau_annuler)

        # Tableau
        self.model = TxTableModel(avec_solde=True)
        # Un clic sur « ▸ ✂ 2 catégories » montre les parts dessous.
        self.model.depliable = True
        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        # Sélection multiple : pointer un relevé entier se faisait sinon
        # ligne à ligne, plusieurs centaines de clics pour un an d'historique.
        self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._menu_contextuel)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.doubleClicked.connect(self.edit_selected)
        self.table.clicked.connect(self.handle_click)

        # Largeurs de colonnes : dates et montants à la largeur de leur
        # contenu, le Libellé prend le reste (voir colonnes_des_operations).
        # Réglées à la main (1 097 px au total), elles débordaient à 1280 px
        # de large : Crédit hors de l'écran, date de valeur réduite à « ⏱ … ».
        h = self.table.horizontalHeader()
        colonnes_des_operations(self.table)
        # Essai de design moderne (11-12-2026) : « Logement › Internet »
        # dans la colonne Catégorie, la colonne Sous-catégorie masquée.
        reunir_categorie_et_sous_categorie(self.table)

        # Tri par clic sur les en-têtes. Au lancement, on reprend le tri choisi
        # la dernière fois ; la première fois, la date, de la plus récente à la
        # plus ancienne — l'ordre habituel du relevé.
        self.table.setSortingEnabled(True)
        h.setSortIndicatorShown(True)
        self.table.sortByColumn(*lire_tri(self.model.columnCount()))
        # Branché APRÈS le tri de départ : seuls les changements suivants
        # sont enregistrés.
        h.sortIndicatorChanged.connect(enregistrer_tri)

        # Essai de design moderne (11-12-2026) : le tableau et ses totaux
        # sont posés dans une carte blanche aux coins arrondis, sur le fond
        # gris pâle de la page, comme les cartes du Bilan. Pas de
        # quadrillage : les lignes alternées suffisent à suivre une ligne.
        self.setObjectName("operationsModerne")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(
            f"QWidget#operationsModerne {{ background: {T['moderne_fond']}; }}")
        v.setContentsMargins(12, 10, 12, 10)
        v.setSpacing(10)
        self.carte = QFrame()
        self.carte.setObjectName("carteOperations")
        self.carte.setStyleSheet(
            f"QFrame#carteOperations {{ background: {T['moderne_carte']}; "
            f"border: 1px solid {T['moderne_bord']}; border-radius: 12px; }}")
        dans_carte = QVBoxLayout(self.carte)
        # Marges d'un pixel : le trait de la carte reste visible autour du
        # tableau, qui n'a plus de cadre à lui.
        dans_carte.setContentsMargins(1, 6, 1, 0)
        dans_carte.setSpacing(0)
        self.table.setShowGrid(False)
        self.table.setFrameShape(QFrame.NoFrame)
        # En-têtes gris, sans relief, soulignés d'un trait fin.
        self.table.setStyleSheet(
            f"QTableView {{ background: {T['moderne_carte']}; "
            f"alternate-background-color: {T['moderne_fond']}; border: none; }}"
            f"QHeaderView::section {{ background: {T['moderne_carte']}; "
            f"color: {T['moderne_discret']}; border: none; "
            f"border-bottom: 1px solid {T['moderne_bord']}; padding: 5px 2px; }}")
        dans_carte.addWidget(self.table, 1)
        v.addWidget(self.carte, 1)
        self.etat_vide = EtatVide(self.table)   # texte posé à chaque refresh

        # Récapitulatif sous le tableau. Débit, Crédit et Total suivent les
        # lignes affichées (filtres compris) ; les deux soldes sont ceux du
        # compte entier. Rangés « en flux » comme les filtres : en moitié
        # d'écran ils passent sur deux lignes au lieu d'élargir la fenêtre.
        self.recap = QFrame()
        self.recap.setObjectName("recapOperations")
        recap_flux = FlowLayout(self.recap, marge=4, espacement=18)
        self.lbl_debit = QLabel()
        self.lbl_credit = QLabel()
        self.lbl_total = QLabel()
        self.lbl_banque = QLabel()
        self.lbl_final = QLabel()
        self.lbl_banque.setToolTip(
            "Le solde de la banque : le solde de départ plus les opérations "
            "pointées dont la date de valeur est passée. C'est celui du Bilan.")
        self.lbl_final.setToolTip(
            "Le solde de départ plus toutes les opérations du compte, pointées "
            "ou non, y compris celles datées d'avance : le solde quand tout "
            "sera passé en banque.")
        for lbl in (self.lbl_debit, self.lbl_credit, self.lbl_total,
                    self.lbl_banque, self.lbl_final):
            recap_flux.addWidget(lbl)
        # Pied de la carte : un trait fin le sépare du tableau.
        self.recap.setStyleSheet(
            f"QFrame#recapOperations {{ background: transparent; border: none; "
            f"border-top: 1px solid {T['moderne_bord']}; border-radius: 0px; }}"
            f"QLabel {{ color: {T['moderne_titre']}; padding: 4px 6px; }}")
        dans_carte.addWidget(self.recap)

        # Raccourcis — portée limitée à cette vue : sans cela, ils resteraient
        # actifs depuis les autres onglets (la vue est masquée, pas détruite)
        # et Suppr pourrait viser une ligne invisible.
        for key, slot in (("Delete", self.delete_selected),
                          ("Insert", self.add_tx),
                          ("Space", self.basculer_pointage_selection),
                          ("Return", self.edit_selected)):
            sc = QShortcut(QKeySequence(key), self, activated=slot)
            sc.setContext(Qt.WidgetWithChildrenShortcut)

    def reload_from_db(self):
        # Changement de compte : « Annuler » viserait des lignes d'un autre
        # compte que celui affiché, le bandeau n'a plus de sens.
        if self._supprimees and self.db.compte_id != self._compte_suppression:
            self._oublier_suppression()
        self.btn_virement.setVisible(len(self.db.list_comptes()) > 1)
        self.transactions = [dict(r) for r in self.db.list_tx()]
        # Opérations ventilées : leurs parts voyagent avec elles sous la clé
        # « _parts » (le soulignement la tient à l'écart des écritures).
        parts = self.db.parts_par_operation()
        for t in self.transactions:
            if t["id"] in parts:
                t["_parts"] = parts[t["id"]]
        # Catégories disponibles, celles des parts comprises : filtrer sur
        # « Maison » doit retrouver un ticket dont une part y est rangée.
        cats = sorted(
            {t.get("categorie") for t in self.transactions if t.get("categorie")}
            | {p["categorie"] for lst in parts.values() for p in lst})
        # Les opérations qui ont une facture jointe portent un 📎 (le champ
        # « a_pieces » n'est pas en base : il sert seulement à l'affichage).
        avec_pieces = self.db.tx_ids_avec_pieces()
        for t in self.transactions:
            t["a_pieces"] = t["id"] in avec_pieces
        current = self.cat_filter.currentText()
        self.cat_filter.blockSignals(True)
        self.cat_filter.clear()
        self.cat_filter.addItem("Toutes")
        self.cat_filter.addItems(cats)
        idx = self.cat_filter.findText(current)
        if idx >= 0:
            self.cat_filter.setCurrentIndex(idx)
        self.cat_filter.blockSignals(False)
        # Types d'opération disponibles (Carte bancaire, Virement, …)
        # Une ligne par type tel qu'il s'affiche : « Cheque » et « Chèque »
        # (import Qonto d'avant le 06-11-2026) ne font qu'un « Chèque », qui
        # montre tous les chèques (contrôle des textes, A1).
        optypes = sorted(set(type_affiche((t.get("type") or "").strip())
                             for t in self.transactions
                             if (t.get("type") or "").strip()))
        cur_opt = self.optype_filter.currentData()
        self.optype_filter.blockSignals(True)
        self.optype_filter.clear()
        self.optype_filter.addItem("Tous", "Tous")
        for typ in sorted(optypes, key=deaccent):
            self.optype_filter.addItem(typ, typ)
        idx2 = self.optype_filter.findData(cur_opt)
        if idx2 >= 0:
            self.optype_filter.setCurrentIndex(idx2)
        self.optype_filter.blockSignals(False)
        self.refresh()

    def _eff_date(self, t: dict) -> str:
        """Date effective selon le mode choisi."""
        if self.date_mode == "valeur":
            return t.get("date_valeur") or t.get("date", "")
        return t.get("date", "")

    # ── Période au choix ────────────────────────────────────────────
    def ouvrir_periode_au_choix(self):
        """Bouton « 📅 Du … au … » : demande les deux dates."""
        dlg = PeriodeAuChoixDialog(self, self.period,
                                   actuelle=self.periode_choisie)
        if dlg.exec() == QDialog.Accepted:
            self.choisir_periode(*dlg.valeurs())

    def choisir_periode(self, debut: str, fin: str) -> bool:
        """Affiche les opérations du `debut` au `fin` (ISO, compris).
        Refuse une fin avant le début (rien ne change) : renvoie False."""
        if erreur_periode(date.fromisoformat(debut), date.fromisoformat(fin)):
            return False
        self.periode_choisie = (debut, fin)
        self.lbl_periode.setText(
            f"<b>Période au choix :</b> du {fmt_date_fr(debut)} "
            f"au {fmt_date_fr(fin)}")
        self.bandeau_periode.setVisible(True)
        self.refresh()
        return True

    def revenir_barre_du_haut(self):
        """Bouton « ✕ Revenir à la barre du haut »."""
        self.periode_choisie = None
        self.bandeau_periode.setVisible(False)
        self.refresh()

    def _dans_la_periode(self, t: dict) -> bool:
        """L'opération tombe-t-elle dans la période affichée ? Celle au
        choix si elle est posée, sinon celle de la barre du haut. La date
        comparée suit le mode « date d'opération / date de valeur »."""
        d = self._eff_date(t)
        if self.periode_choisie:
            # Dates ISO : l'ordre alphabétique est celui du calendrier.
            debut, fin = self.periode_choisie
            return bool(d) and debut <= d[:10] <= fin
        return in_period(d, self.period)

    def refresh(self):
        # Recherche : mêmes règles que la Recherche globale (module
        # recherche) — sans accents, chaque mot requis, montants (45,30 /
        # 45.30 / -45,30 €) et dates (12/05/2026) reconnus avec « Tout ».
        words = mots_cherches(self.search.text())
        champ = self.champ_recherche.currentData() or "tout"
        cat = self.cat_filter.currentText()
        tp = self.type_filter.currentText()
        opt = self.optype_filter.currentData()
        pt = self.pt_filter.currentText()

        # « Non pointées » répond à la question « que reste-t-il à pointer ? ».
        # La réponse ne s’arrête pas au mois affiché : une opération oubliée en
        # juillet doit apparaître même si l’écran est sur août. Le filtre de
        # période est donc mis de côté pour ce seul choix.
        toutes_periodes = (pt == "Non pointées")

        def keep(t: dict) -> bool:
            if not toutes_periodes and not self._dans_la_periode(t):
                return False
            if not correspond(t, words, champ):
                return False
            if (cat and cat != "Toutes" and t.get("categorie") != cat
                    and not any(p["categorie"] == cat
                                for p in t.get("_parts", ()))):
                return False
            if (opt and opt != "Tous"
                    and type_affiche((t.get("type") or "").strip()) != opt):
                return False
            if tp == "Débit" and t.get("montant", 0) >= 0:
                return False
            if tp == "Crédit" and t.get("montant", 0) <= 0:
                return False
            if pt == "Pointées" and not t.get("pointee"):
                return False
            if pt == "Non pointées" and t.get("pointee"):
                return False
            # Échéances saisies d'avance et toujours en attente : celles qui
            # sont passées en banque ne sont plus des prévisions.
            if pt == "Échéances prévues" and (not t.get("prevue")
                                              or t.get("pointee")):
                return False
            return True

        # Quand le tri porte sur une date, il suit le sélecteur « Date » :
        # inutile de trier sur la date d'opération quand l'écran raisonne en
        # date de valeur. Un tri sur une autre colonne n'est pas touché.
        entete = self.table.horizontalHeader()
        col = entete.sortIndicatorSection()
        if col in (TxTableModel.COL_DATE_OP, TxTableModel.COL_DATE_VALEUR):
            voulue = (TxTableModel.COL_DATE_VALEUR if self.date_mode == "valeur"
                      else TxTableModel.COL_DATE_OP)
            if col != voulue:
                self.table.sortByColumn(voulue, entete.sortIndicatorOrder())

        # Solde après chaque opération, calculé sur TOUTES les opérations du
        # compte (pas sur les lignes filtrées) : un filtre ne doit pas changer
        # le solde affiché en face d'une opération.
        depart = self.db.get_setting("initial_balance", "0")
        try:
            depart = float(depart)
        except ValueError:
            depart = 0.0
        # Les non pointées comptent dans ce solde-ci, celles d'avant la
        # coupure d'un archivage comprises.
        depart += self.db.attente_avant_coupure()[1]
        date_depart = self.db.get_setting("initial_date", "2025-01-01")
        soldes = calculer_soldes_courants(
            self.transactions, depart, date_depart, self.date_mode)
        for t in self.transactions:
            t["solde_courant"] = soldes.get(t["id"])

        self.filtered = [t for t in self.transactions if keep(t)]
        # Ordre de base par date effective ; si l'utilisateur a choisi une
        # autre colonne en cliquant sur un en-tête, ce tri-là reprend la main.
        self.filtered.sort(key=self._eff_date, reverse=True)
        charger_en_conservant_le_tri(self.table, self.model, self.filtered)
        # Tableau vide : dire pourquoi, et comment commencer.
        filtres = (words or cat not in ("", "Toutes") or opt not in ("", "Tous")
                   or tp not in ("", "Tous") or pt not in ("", "Toutes"))
        if not self.transactions:
            vide = ("Aucune opération pour l'instant.\nImportez le relevé "
                    "téléchargé chez votre banque (Importer un relevé, en haut "
                    "de l'écran), ou saisissez une opération (Nouvelle opération, en haut "
                    "de l'écran).")
        elif filtres:
            vide = ("Aucune opération ne correspond aux filtres choisis.\n"
                    "Remettez « Toutes » ou « Tous » dans les menus, ou "
                    "videz la recherche.")
        elif self.periode_choisie:
            vide = ("Aucune opération sur cette période.\nChangez les dates "
                    "(📅 Changer les dates…), ou revenez à la barre du haut.")
        else:
            vide = ("Aucune opération sur cette période.\nChoisissez une "
                    "autre période en haut, ou « Toute la période ».")
        self.etat_vide.changer_texte(vide)

        pointed = [t for t in self.filtered if t.get("pointee")]
        solde_p = sum(t.get("montant", 0) for t in pointed)
        # En haut, seulement le nombre de lignes : le « mouvement » (la somme
        # des lignes affichées, que le Bilan appelle ainsi — relecture du
        # 30/09/2026) est le « Total » de la barre du bas, et sa bulle d'aide
        # garde la date utilisée et la part des lignes pointées.
        mode_lbl = "date de valeur" if self.date_mode == "valeur" else "date d'opération"
        txt = pluriel(len(self.filtered), 'opération', 'opérations')
        if toutes_periodes:
            # Sinon on croirait que le mois choisi contient toutes ces lignes.
            txt = "toute la période — " + txt
        elif self.periode_choisie:
            # Le compteur cite la période au choix : la liste ne suit plus
            # la barre du haut, il faut pouvoir le lire sans chercher.
            txt += (f" du {fmt_date_fr(self.periode_choisie[0])} "
                    f"au {fmt_date_fr(self.periode_choisie[1])}")
        aide = (f"Mouvement ({mode_lbl}) : Débit plus Crédit des lignes "
                f"affichées, la période et les filtres choisis comptant.")
        if pointed:
            aide += f"\n✔ pointées : {fmt_euro(solde_p)}"
        self.lbl_total.setToolTip(aide)
        self.lbl_count.setText(txt)

        # Récapitulatif du bas
        debit = sum(t.get("montant", 0) for t in self.filtered
                    if t.get("montant", 0) < 0)
        credit = sum(t.get("montant", 0) for t in self.filtered
                     if t.get("montant", 0) > 0)
        banque = self.db.soldes_compte(
            self.db.compte_id, date.today().isoformat())["banque"]
        self.lbl_debit.setText(f"<b>Débit :</b> {fmt_euro(debit)}")
        self.lbl_credit.setText(f"<b>Crédit :</b> {fmt_euro(credit)}")
        self.lbl_total.setText(f"<b>Total :</b> {fmt_euro(debit + credit)}")
        self.lbl_banque.setText(f"<b>Solde en banque :</b> {fmt_euro(banque)}")
        self.lbl_final.setText(
            f"<b>Solde final :</b> "
            f"{fmt_euro(solde_final(self.transactions, depart, date_depart))}")

    # ── Actions ─────────────────────────────────────────────────────
    def selected_tx_id(self) -> Optional[str]:
        idx = self.table.currentIndex()
        if not idx.isValid():
            return None
        return self.model.item(idx.row(), 0).data(Qt.UserRole)

    def operations_affichees(self) -> list[dict]:
        """Les opérations visibles, dans l'ordre du tableau (le tri choisi en
        cliquant sur un en-tête compris)."""
        par_id = {t["id"]: t for t in self.filtered}
        ops = []
        for r in range(self.model.rowCount()):
            item = self.model.item(r, 0)
            # Les lignes des parts (opération dépliée) ne sont pas des
            # opérations : sinon le ticket sortirait trois fois dans le CSV.
            if item is None or item.data(PART_ROLE):
                continue
            t = par_id.get(item.data(Qt.UserRole))
            if t is not None:
                ops.append(t)
        return ops

    def exporter_csv(self):
        """Bouton « Exporter » : les lignes affichées vers un fichier CSV,
        proposé dans le dossier Documents."""
        ops = self.operations_affichees()
        if not ops:
            QMessageBox.information(self, "Rien à exporter",
                "Aucune opération affichée : rien à exporter.")
            return
        dossier = QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation)
        nom = f"Pecule-operations-{date.today().isoformat()}.csv"
        chemin, _ = QFileDialog.getSaveFileName(
            self, "Exporter les opérations affichées",
            os.path.join(dossier, nom), "Fichier CSV pour Excel (*.csv)")
        if not chemin:
            return
        # Jamais par-dessus le fichier de comptes (audit du 14/10/2026, A01) :
        # le nom choisi est vérifié tel quel, puis avec son extension.
        raison = destination_refusee(chemin, self.db.path)
        chemin = avec_extension(chemin, ".csv")
        raison = raison or destination_refusee(chemin, self.db.path)
        if raison:
            QMessageBox.warning(self, "Export impossible", raison)
            return
        try:
            n = ecrire_csv_operations(chemin, ops)
        except OSError as e:
            # Le cas courant : le même fichier est encore ouvert dans Excel.
            QMessageBox.warning(self, "Export impossible",
                f"Le fichier n'a pas pu être enregistré.\n\n{erreur_en_clair(e)}")
            return
        boite = QMessageBox(QMessageBox.Information, "Exporter",
            f"{n} opération{'s' if n > 1 else ''} exportée{'s' if n > 1 else ''} "
            f"dans :\n{chemin_lisible(chemin)}", parent=self)
        ouvrir = boite.addButton("Ouvrir le fichier", QMessageBox.AcceptRole)
        boite.addButton(QMessageBox.Close)
        boite.exec()
        if boite.clickedButton() is ouvrir:
            # Fichier local ouvert par le programme choisi par Windows
            # (Excel, LibreOffice…) : aucun accès réseau.
            QDesktopServices.openUrl(QUrl.fromLocalFile(chemin))

    def selected_tx_ids(self) -> list:
        """Identifiants de toutes les lignes sélectionnées, dans l'ordre du
        tableau. La sélection porte sur la ligne entière (SelectRows)."""
        lignes = sorted({idx.row() for idx in self.table.selectedIndexes()})
        ids = []
        for r in lignes:
            item = self.model.item(r, 0)
            # Une ligne de part désigne son opération : celle-ci ne compte
            # qu'une fois, même si l'opération et ses parts sont sélectionnées.
            if (item is not None and item.data(Qt.UserRole)
                    and item.data(Qt.UserRole) not in ids):
                ids.append(item.data(Qt.UserRole))
        return ids

    def pointer_selection(self, pointee: bool):
        """Pointe (ou dépointe) d'un coup toutes les lignes sélectionnées.

        Passe par toggle_pointee, qui confirme au passage les échéances
        saisies d'avance : pointer, c'est dire que la banque l'a passée."""
        ids = self.selected_tx_ids()
        if not ids:
            return
        par_id = {t["id"]: t for t in self.transactions}
        with self.db.batch():
            for tx_id in ids:
                t = par_id.get(tx_id)
                if t is None or bool(t.get("pointee")) == pointee:
                    continue
                self.db.toggle_pointee(tx_id)
        # Une seule relecture : la fenêtre principale ne recharge plus cette
        # vue derrière elle (audit indépendant du 04-11-2026, T08).
        self.reload_from_db()
        self.tx_changed.emit()

    def basculer_pointage_selection(self):
        """Barre d'espace : pointe la sélection, ou la dépointe si tout est
        déjà pointé — la même logique qu'une case à cocher."""
        ids = set(self.selected_tx_ids())
        if not ids:
            return
        deja = [t for t in self.transactions
                if t["id"] in ids and t.get("pointee")]
        self.pointer_selection(len(deja) < len(ids))

    def _menu_contextuel(self, position):
        """Clic droit sur la liste : les actions qui portent sur la
        sélection, avec leur nombre — c'est là qu'on découvre qu'on peut
        traiter plusieurs lignes d'un coup."""
        menu = self._construire_menu()
        if menu is not None:
            menu.exec(self.table.viewport().mapToGlobal(position))

    def _construire_menu(self):
        """Le menu lui-même, sans l'ouvrir (séparé pour être vérifiable)."""
        ids = self.selected_tx_ids()
        if not ids:
            return None
        n = len(ids)
        quoi = "cette opération" if n == 1 else f"ces {n} opérations"
        menu = QMenu(self)
        # Seulement ce qui changerait quelque chose : « Pointer » était
        # proposé sur une opération déjà pointée (contrôle du 16-12-2026).
        # Une sélection mélangée garde les deux.
        choisies = [t for t in self.transactions if t["id"] in set(ids)]
        pointees = sum(1 for t in choisies if t.get("pointee"))
        if pointees < len(choisies) or not choisies:
            menu.addAction(f"\u2714 Pointer {quoi}",
                           lambda: self.pointer_selection(True))
        if pointees:
            menu.addAction(f"Dépointer {quoi}",
                           lambda: self.pointer_selection(False))
        menu.addSeparator()
        if n == 1:
            menu.addAction("\u270f Modifier", self.edit_selected)
            # Deux achats le m\u00eame jour au m\u00eame endroit (05/11/2026) :
            # une nouvelle op\u00e9ration d\u00e9j\u00e0 remplie, \u00e0 ajuster puis enregistrer.
            menu.addAction("\U0001f4cb Dupliquer\u2026", self.dupliquer_selection)
            # R\u00e9partir un ticket entre plusieurs cat\u00e9gories (branche d'essai).
            menu.addAction("\u2702 Ventiler entre plusieurs cat\u00e9gories\u2026",
                           self.ventiler_selection)
            # Factures jointes (pi\u00e8ces) : joindre, ouvrir, retirer.
            menu.addSeparator()
            menu.addAction("\U0001f4ce Joindre une facture\u2026",
                           self.joindre_facture)
            for piece in self.db.pieces_de(ids[0]):
                menu.addAction(f"\U0001f4c4 Ouvrir \u00ab {piece['nom']} \u00bb",
                               lambda p=piece: self.ouvrir_facture(p))
            for piece in self.db.pieces_de(ids[0]):
                menu.addAction(f"\u2716 Retirer \u00ab {piece['nom']} \u00bb\u2026",
                               lambda p=piece: self.retirer_facture(p))
            menu.addSeparator()
        de_quoi = "de cette op\u00e9ration" if n == 1 else f"de ces {n} op\u00e9rations"
        menu.addAction(f"\U0001f3f7 Changer la cat\u00e9gorie {de_quoi}\u2026",
                       self.recategoriser_selection)
        menu.addAction(f"\U0001f5d1 Supprimer {quoi}", self.delete_selected)
        return menu

    # ── Factures jointes ────────────────────────────────────────────
    def _dossier_depart_factures(self) -> str:
        """Dernier dossier de factures utilisé, sinon « Documents »."""
        return (getattr(self, "_dossier_factures", "")
                or QStandardPaths.writableLocation(
                    QStandardPaths.DocumentsLocation))

    def joindre_facture(self):
        """Clic droit « Joindre une facture… » : copie le fichier choisi dans
        les données de Pécule et le relie à l'opération sélectionnée."""
        ids = self.selected_tx_ids()
        if len(ids) != 1:
            return
        chemin, _ = QFileDialog.getOpenFileName(
            self, "Choisissez la facture à joindre",
            self._dossier_depart_factures(),
            "Factures (*.pdf *.png *.jpg *.jpeg)")
        if not chemin:
            return                       # l'utilisateur a renoncé
        self._dossier_factures = os.path.dirname(chemin)
        try:
            self.db.ajouter_piece(ids[0], chemin)
        except (OSError, ValueError) as e:
            QMessageBox.warning(self, "Facture non jointe", erreur_en_clair(e))
            return
        self.reload_from_db()

    def ouvrir_facture(self, piece):
        """Ouvre la copie de la facture avec le programme choisi par Windows
        (lecteur de PDF, visionneuse d'images) : aucun accès réseau."""
        try:
            chemin = self.db.chemin_piece(piece)
        except ValueError as e:
            QMessageBox.warning(self, "Facture introuvable", erreur_en_clair(e))
            return
        if not chemin.is_file():
            QMessageBox.warning(
                self, "Facture introuvable",
                f"Le fichier « {piece['nom']} » n'est plus dans le dossier "
                f"des factures de Pécule :\n{chemin.parent}\n\n"
                "Retirez cette facture, puis joignez-la de nouveau.")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(chemin)))

    def retirer_facture(self, piece):
        """Détache la facture de l'opération. La copie de Pécule part dans
        la réserve (effacée au bout d'environ 13 mois) : le fichier
        d'origine reste où il est."""
        if not confirmer(
                self, "Retirer la facture",
                f"Retirer « {piece['nom']} » de cette opération ?\n\n"
                "La copie gardée par Pécule sera effacée dans 13 mois "
                "environ (le temps que vos sauvegardes la retrouvent) ; "
                "votre fichier d'origine n'est pas touché.",
                "Retirer la facture", garder="Garder", danger=True):
            return
        self.db.retirer_piece(piece["id"])
        self.reload_from_db()

    def rapprocher_factures(self):
        """Bouton « Rapprocher des factures » : choisir un dossier, puis
        cocher les liens proposés (voir dialogs_pieces)."""
        dossier = QFileDialog.getExistingDirectory(
            self, "Choisissez le dossier qui contient les factures",
            self._dossier_depart_factures())
        if not dossier:
            return
        self._dossier_factures = dossier
        dlg = RapprocherFacturesDialog(self, self.db, dossier)
        dlg.exec()
        if dlg.nb_jointes:
            self.reload_from_db()

    def recategoriser_selection(self):
        """Clic droit \u00ab Changer la cat\u00e9gorie\u2026 \u00bb : une seule question pour
        toute la s\u00e9lection, au lieu d'ouvrir chaque op\u00e9ration."""
        ids = self.selected_tx_ids()
        if not ids:
            return
        # L'ensemble est fait UNE fois (audit T08) : refait pour chaque
        # opération parcourue, la préparation devenait très lente sur une
        # longue sélection.
        ids_choisis = set(ids)
        choisies = [t for t in self.transactions if t["id"] in ids_choisis]
        # Pr\u00e9-remplissage seulement si toute la s\u00e9lection est d\u00e9j\u00e0 rang\u00e9e au
        # m\u00eame endroit ; sinon la fen\u00eatre s'ouvre vide.
        cats = {t.get("categorie") or "" for t in choisies}
        scs = {t.get("sous_cat") or "" for t in choisies}
        cat = cats.pop() if len(cats) == 1 else ""
        sc = scs.pop() if cat and len(scs) == 1 else ""
        dlg = CategorieEnMasseDialog(self, len(ids),
                                     self.db.categories_proposees(),
                                     self.transactions, cat, sc)
        if dlg.exec() != QDialog.Accepted:
            return
        categorie, sous_cat = dlg.values()
        if categorie:
            self.appliquer_categorie(ids, categorie, sous_cat)

    def ventiler_selection(self, rang: Optional[int] = None):
        """Clic droit « Ventiler… » : répartit l'opération choisie entre
        plusieurs catégories. L'opération elle-même (montant, date, pointage)
        ne change pas ; ses parts sont enregistrées à côté.
        `rang` : la part double-cliquée, dont la sous-catégorie reçoit le
        curseur."""
        tx_id = self.selected_tx_id()
        tx = next((t for t in self.transactions if t["id"] == tx_id), None)
        if tx is None:
            return
        dlg = VentilationDialog(self, tx, self.db.parts_de(tx_id),
                                self.db.categories_proposees(), self.transactions)
        if rang is not None and rang < len(dlg.lignes):
            dlg.lignes[rang].sous_cat.setFocus()
        dlg.enregistreur = lambda parts: self.db.enregistrer_parts(tx_id, parts)
        if dlg.exec() == QDialog.Accepted:
            self.reload_from_db()
            self.tx_changed.emit()

    def appliquer_categorie(self, ids: list[str], categorie: str, sous_cat: str):
        """Range les op\u00e9rations d\u00e9sign\u00e9es dans la cat\u00e9gorie donn\u00e9e. Les r\u00e8gles
        auto ne sont pas touch\u00e9es : seules ces op\u00e9rations-l\u00e0 changent.

        Les opérations ventilées sont laissées de côté (leurs parts ont été
        réparties à la main), et un message le dit."""
        ventilees = self.db.ids_ventilees() & set(ids)
        with self.db.batch():
            for tx_id in ids:
                if tx_id in ventilees:
                    continue
                self.db.update_tx(tx_id, {"categorie": categorie,
                                          "sous_cat": sous_cat})
        self.reload_from_db()
        self.tx_changed.emit()
        if ventilees:
            n = len(ventilees)
            QMessageBox.information(
                self, "Opérations ventilées inchangées",
                f"{pluriel(n, 'opération ventilée', 'opérations ventilées')} "
                f"entre plusieurs catégories {accorde(n, 'garde', 'gardent')} "
                f"{accorde(n, 'ses', 'leurs')} parts. Pour {accorde(n, 'la', 'les')} "
                "changer : clic droit › Ventiler…")

    def handle_click(self, index):
        """Clic sur la colonne P → bascule le pointage. Clic sur la catégorie
        d'une opération ventilée → montre ou cache ses parts."""
        if clic_deplie(self.table, self.model, index, self.filtered):
            return
        item = self.model.item(index.row(), 0)
        if item is None:
            return
        tx_id = item.data(Qt.UserRole)
        est_part = bool(item.data(PART_ROLE))
        # Une ligne de part ne se pointe pas : c'est l'opération qui se pointe.
        if index.column() != 0 or est_part:
            return
        if not tx_id:
            return
        self.db.toggle_pointee(tx_id)
        # Relire la base plutôt que corriger la copie à la main : pointer
        # confirme aussi une échéance prévue, ce que la copie ignorait (seul
        # un second rechargement, supprimé par l'audit T08, le rattrapait).
        self.reload_from_db()
        self.tx_changed.emit()

    def add_tx(self):
        """Saisie d'une opération. Le bouton « Enregistrer et nouvelle » de la
        fenêtre relance le tour de boucle : on rouvre une fenêtre vide, avec
        la liste des catégories reconstruite (celle qu'on vient de créer y
        figure) et le tableau déjà rafraîchi."""
        # Date de l'opération précédente de l'enchaînement : la fenêtre
        # suivante part de là (signalé le 03-12-2026 : on saisit souvent un
        # relevé passé, et la date revenait chaque fois au jour même). Un
        # nouveau clic sur « Nouvelle opération » repart de la date du jour.
        self._enchainer_saisies(None)

    def _enchainer_saisies(self, date_depart):
        """La boucle de saisie, partie de `date_depart` (ou du jour)."""
        self._date_enchainee = date_depart
        while True:
            if not self._add_tx_une_fois(date_proposee=self._date_enchainee):
                return

    def dupliquer_selection(self):
        """Clic droit « Dupliquer… » : la fenêtre « Nouvelle opération »
        s'ouvre remplie comme l'opération choisie (sans son pointage). Rien
        n'est écrit tant qu'on n'a pas cliqué sur Enregistrer."""
        tx_id = self.selected_tx_id()
        modele = next((t for t in self.transactions if t["id"] == tx_id), None)
        if modele is None:
            return
        # « Enregistrer et nouvelle » enchaîne ensuite sur des fenêtres vides.
        if self._add_tx_une_fois(modele):
            self._enchainer_saisies(self._date_enchainee)

    def _add_tx_une_fois(self, modele: Optional[dict] = None,
                         date_proposee: Optional[str] = None) -> bool:
        """Un seul passage. Renvoie True s'il faut enchaîner une saisie.
        `modele` : opération à recopier (« Dupliquer… ») ; `date_proposee` :
        date de départ d'une fenêtre vide (enchaînement)."""
        cats = self.db.categories_proposees()
        # Les règles auto passent avant l'historique pour la catégorie
        # proposée d'un libellé connu (contrôle du 16-12-2026).
        regles = [dict(r) for r in self.db.list_rules()]
        dlg = TxDialog(self, None, cats, self.transactions, modele=modele,
                       date_proposee=date_proposee, regles=regles)
        saisie = {}

        def enregistrer(v):
            # Appelée par la fenêtre AVANT de se fermer (audit du 04-11-2026,
            # T05) : si l'écriture échoue, la saisie reste à l'écran.
            # Libellé et montant sont déjà vérifiés par la fenêtre.
            v_db = {k: v[k] for k in v if not k.startswith("_")}
            v_db["id"] = str(uuid.uuid4())
            v_db["libelle_op"] = v_db["libelle"]
            # Une saisie manuelle n'a pas de référence bancaire, sauf le
            # numéro d'un chèque, que le formulaire renvoie dans « reference ».
            v_db.setdefault("reference", "")
            # batch() : tout ou rien, rien ne reste à moitié écrit.
            with self.db.batch():
                self.db.insert_tx(v_db)
            saisie.update(v=v, v_db=v_db)

        dlg.enregistreur = enregistrer
        if dlg.exec() != QDialog.Accepted or not saisie:
            return False
        self._suites_de_saisie(saisie["v"], saisie["v_db"])
        self.reload_from_db()
        self.tx_changed.emit()
        # Retenue pour la fenêtre suivante si l'on enchaîne (voir add_tx).
        self._date_enchainee = saisie["v_db"].get("date") or None
        return bool(getattr(dlg, "enchainer", False))

    def _suites_de_saisie(self, v: dict, v_db: dict):
        """Règle et récurrence demandées dans la fenêtre : traitement commun
        aux trois écrans qui l'ouvrent (suites_saisie.py, audit U01)."""
        n = appliquer_suites(self, self.db, v, v_db)
        if n:
            self.lbl_count.setText(
                f"{pluriel(n, 'opération', 'opérations')} "
                f"{accorde(n, 'recatégorisée', 'recatégorisées')} par la règle.")

    def ajouter_virement(self):
        """Virement de compte à compte : les deux opérations d'un seul geste."""
        dlg = VirementDialog(self, self.db.list_comptes(), self.db.compte_id)

        def enregistrer(v):
            # Avant la fermeture de la fenêtre (audit T05) ; creer_virement
            # écrit les deux côtés en une seule fois, ou rien.
            self.db.creer_virement(v["de"], v["vers"], v["date"],
                                   v["montant"], v["note"])

        dlg.enregistreur = enregistrer
        if dlg.exec() != QDialog.Accepted:
            return
        v = dlg.values()
        self.reload_from_db()
        self.tx_changed.emit()
        # Entre deux autres comptes, rien ne change dans la liste affichée.
        if self.db.compte_id not in (v["de"], v["vers"]):
            QMessageBox.information(
                self, "Virement enregistré",
                f"Le virement de « {self.db.nom_compte(v['de'])} » vers "
                f"« {self.db.nom_compte(v['vers'])} » est enregistré sur ces "
                "deux comptes.")

    def _rang_de_la_part(self) -> Optional[int]:
        """Si la ligne choisie est une part (« ↳ part »), son rang parmi les
        parts de son opération (0 = la première) ; None sinon. Les parts
        suivent toujours leur opération dans le tableau, dans l'ordre."""
        idx = self.table.currentIndex()
        if not idx.isValid():
            return None
        ligne = idx.row()
        item = self.model.item(ligne, 0)
        if item is None or not item.data(PART_ROLE):
            return None
        rang = 0
        while ligne - rang - 1 >= 0 and self.model.item(
                ligne - rang - 1, 0).data(PART_ROLE):
            rang += 1
        return rang

    def edit_selected(self):
        tx_id = self.selected_tx_id()
        if not tx_id:
            return
        # Double-clic sur une ligne « ↳ part » : on veut changer CETTE part
        # (sa sous-catégorie, le plus souvent). La fiche de l'opération n'a
        # qu'une sous-catégorie : on ouvre la ventilation à la place
        # (demande de l'auteur, 04-12-2026).
        rang = self._rang_de_la_part()
        if rang is not None:
            self.ventiler_selection(rang)
            return
        tx = next((t for t in self.transactions if t["id"] == tx_id), None)
        if not tx:
            return
        # Parts d'une opération ventilée avant la modification : si le
        # montant change, on dira comment elles ont suivi.
        parts_avant = self.db.parts_de(tx_id)
        cats = self.db.categories_proposees()
        dlg = TxDialog(self, tx, cats, self.transactions,
                       regles=[dict(r) for r in self.db.list_rules()])
        saisie = {}

        def enregistrer(v):
            # Avant la fermeture de la fenêtre (audit T05) ;
            # modifier_avec_liee écrit tout en une seule fois, ou rien.
            v_db = {k: v[k] for k in v if not k.startswith("_")}
            etat = self.db.modifier_avec_liee(tx_id, v_db)
            saisie.update(v=v, v_db=v_db, etat=etat)

        dlg.enregistreur = enregistrer
        if dlg.exec() != QDialog.Accepted or not saisie:
            return
        signaler_cote_protege(self, saisie["etat"])
        signaler_parts_ajustees(self, parts_avant, self.db.parts_de(tx_id))
        self._suites_de_saisie(saisie["v"], saisie["v_db"])
        self.reload_from_db()
        self.tx_changed.emit()

    def delete_selected(self):
        """Supprime toutes les lignes sélectionnées — le nombre est rappelé
        dans la question, la sélection multiple rendant l'erreur plus coûteuse."""
        ids = self.selected_tx_ids()
        if not ids:
            return
        question = ("Supprimer cette opération ?" if len(ids) == 1
                    else f"Supprimer ces {len(ids)} opérations ?")
        # Une seule : la nommer, pour qu'on voie si c'est la bonne.
        if len(ids) == 1:
            for t in self.transactions:
                if t["id"] == ids[0]:
                    question += (f"\n\n« {t['libelle']} » — "
                                 f"{fmt_date_fr(t['date'])} — "
                                 f"{fmt_euro(t['montant'])}")
        # Virements : l'autre côté part aussi, sauf s'il est déjà pointé, car
        # il correspond alors au relevé de son compte.
        liees = [l for l in map(self.db.operation_liee, ids)
                 if l and l["id"] not in ids]
        a_retirer = [l for l in liees if not l["pointee"]]
        if a_retirer:
            noms = ", ".join(f"« {self.db.nom_compte(l['compte_id'])} »"
                             for l in a_retirer)
            question += (f"\n\nC'est un virement : l'opération liée sur {noms} "
                         "sera supprimée aussi.")
        if len(a_retirer) < len(liees):
            question += ("\n\nL'opération liée, déjà pointée, est conservée "
                         "sur son compte.")
        # « Oui » par défaut, choisi exprès : cette suppression s'annule d'un
        # clic (bandeau « ↩ Annuler »), contrairement à celles qui passent
        # par confirmer().
        titre = ("Supprimer l'opération" if len(ids) == 1
                 else "Supprimer les opérations")
        if not confirmer(self, titre, question,
                         action=("Supprimer" if len(ids) == 1
                                 else f"Supprimer les {len(ids)}"),
                         danger=True, action_par_defaut=True):
            return
        # Copie complète des lignes AVANT de les effacer : c'est ce que le
        # bouton « Annuler » remettra en place.
        # Les parts d'une opération ventilée sont dans la copie (clé
        # « _parts ») ; celles de l'autre côté d'un virement sont relues ici.
        par_id = {t["id"]: dict(t) for t in self.transactions}
        copies = [par_id[i] for i in ids if i in par_id]
        for l in a_retirer:
            l["_parts"] = self.db.parts_de(l["id"])
        avant = [dict(t) for t in self.db.list_tx()]
        with self.db.batch():
            for tx_id in ids:
                self.db.delete_tx(tx_id)
            for l in a_retirer:
                self.db.delete_tx(l["id"])
        sautees = self._proposer_de_sauter(avant, copies)
        self.reload_from_db()
        copies += a_retirer       # « Annuler » remet aussi l'autre côté
        self._supprimees = copies
        self._sautees_par_suppression = sautees
        self._compte_suppression = self.db.compte_id
        n = len(copies)
        self.lbl_annuler.setText(
            f"{n} opération{'s' if n > 1 else ''} "
            f"supprimée{'s' if n > 1 else ''}.")
        self.bandeau_annuler.setVisible(bool(copies))
        self.tx_changed.emit()

    def annuler_suppression(self):
        """Bouton « Annuler la suppression » : remet les lignes effacées."""
        if not self._supprimees:
            return
        with self.db.batch():
            self.db.restaurer_tx(self._supprimees)
            # L'opération revient : l'échéance qu'elle couvre n'est plus sautée.
            for rec_id, d in getattr(self, "_sautees_par_suppression", []):
                self.db.retablir_echeance(rec_id, d)
        self._oublier_suppression()
        self.reload_from_db()
        self.tx_changed.emit()

    def _oublier_suppression(self):
        """Ferme le bandeau ; la suppression devient définitive."""
        self._supprimees = []
        self._sautees_par_suppression = []
        self._compte_suppression = None
        self.bandeau_annuler.setVisible(False)

    def _proposer_de_sauter(self, avant: list[dict],
                            supprimees: list[dict]) -> list[tuple]:
        """Après la suppression d'une échéance prévue, demande si elle est
        sautée ce mois-ci (20-10-2026).

        Sans cette question, le Prévisionnel ne voyait plus d'opération qui
        couvre l'échéance et l'attendait de nouveau : un péage sans passage ce
        mois-là, supprimé à la main, restait compté dans les sorties à venir.
        Retourne les (récurrence, date) sautées, pour « Annuler »."""
        if not any(t.get("prevue") for t in supprimees):
            return []          # une opération ordinaire : rien à demander
        recs = [dict(r) for r in self.db.list_recurring()]
        apres = [dict(t) for t in self.db.list_tx()]
        decouvertes = echeances_decouvertes(
            recs, avant, apres, [t.get("date", "") for t in supprimees])
        if not decouvertes:
            return []
        noms = "\n".join(f"• {e['libelle']} du {fmt_date_fr(e['date'])} "
                         f"({fmt_euro(e['montant'])})" for e in decouvertes)
        une = len(decouvertes) == 1
        question = (
            ("Cette échéance du Prévisionnel n'a plus d'opération :\n"
             if une else
             "Ces échéances du Prévisionnel n'ont plus d'opération :\n")
            + noms + "\n\n"
            + ("Ne passera-t-elle pas cette fois-ci ? Sautée, elle sort des "
               "sorties à venir et du solde prévu. Sinon, Pécule continue "
               "de l'attendre." if une else
               "Ne passeront-elles pas cette fois-ci ? Sautées, elles sortent "
               "des sorties à venir et du solde prévu. Sinon, Pécule continue "
               "de les attendre."))
        if not confirmer(self, "Échéance prévue supprimée", question,
                         action=("Sauter cette fois-ci" if une
                                 else "Les sauter cette fois-ci"),
                         garder="Continuer de l'attendre" if une
                         else "Continuer de les attendre",
                         action_par_defaut=True):
            return []
        with self.db.batch():
            for e in decouvertes:
                self.db.sauter_echeance(e["rec_id"], e["date"])
        return [(e["rec_id"], e["date"]) for e in decouvertes]
