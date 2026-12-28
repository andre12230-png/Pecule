"""Modèle de table des transactions."""

from typing import Optional

from PySide6.QtCore import QEvent, QObject, QRect, Qt
from PySide6.QtGui import (
    QColor, QFontMetrics, QStandardItemModel, QStandardItem, QBrush, QIcon,
    QPainter, QPalette, QPixmap,
)
from PySide6.QtWidgets import (
    QHeaderView, QLabel, QStyle, QStyledItemDelegate, QToolTip,
)

from ..accords import pluriel
from ..constants import type_affiche
from ..theme import T
from ..utils import (
    couleur_categorie, deaccent, fmt_euro, fmt_date_fr, numero_cheque,
)

# Une pastille par couleur, dessinée une seule fois.
_PASTILLES: dict[str, QIcon] = {}


def pastille_categorie(categorie: str) -> QIcon:
    """Petit rond de la couleur de la catégorie, à poser devant son nom.

    Le nom, lui, s'écrit dans la couleur du texte. Écrits dans la couleur de
    leur catégorie, 13 noms sur 17 passaient sous le contraste minimal de
    4,5 pour 1 (« Virements internes » : 1,78 sur blanc). La pastille garde le
    repère de couleur sans avoir besoin d'être lue : le nom est écrit à côté
    (relecture du 30/09/2026)."""
    couleur = couleur_categorie(categorie)
    if couleur not in _PASTILLES:
        image = QPixmap(12, 12)
        image.fill(Qt.transparent)
        pinceau = QPainter(image)
        pinceau.setRenderHint(QPainter.Antialiasing)
        pinceau.setPen(Qt.NoPen)
        pinceau.setBrush(QColor(couleur))
        pinceau.drawEllipse(1, 1, 10, 10)
        pinceau.end()
        _PASTILLES[couleur] = QIcon(image)
    return _PASTILLES[couleur]


def cellule_categorie(categorie: str) -> QStandardItem:
    """Cellule de tableau pour un nom de catégorie : le nom, lisible, précédé
    de sa pastille de couleur."""
    it = QStandardItem(categorie)
    if categorie:
        it.setIcon(pastille_categorie(categorie))
    return it

# Rôle sous lequel chaque cellule range sa valeur de TRI, distincte du texte
# affiché. Sans cela, un clic sur l'en-tête trierait sur le texte : les dates
# « 12/05/2026 » et les montants « 1 234,56 € » se rangeraient par ordre
# alphabétique, donc n'importe comment.
SORT_ROLE = Qt.UserRole + 1

# Rôle qui marque une ligne de PART d'une opération ventilée, montrée sous
# l'opération quand on l'a dépliée : ce n'est pas une opération (elle ne se
# pointe pas, ne s'exporte pas et ne s'imprime pas en double).
PART_ROLE = Qt.UserRole + 2

# Bulle d'aide de la colonne P : un utilisateur a demandé « un raccourci pour
# pointer » alors que la barre d'espace existe depuis la 1.33.0 — on la montre
# là où l'on pointe.
AIDE_POINTAGE = (
    "Cliquer pour pointer ou dépointer.\n"
    "Raccourci : barre d'espace, sur une ou plusieurs lignes\n"
    "sélectionnées (Ctrl+clic ou Maj+clic).")


def case_a_cocher(cochee: bool, verrouillee: bool = False) -> QStandardItem:
    """Cellule « à cocher » d'un assistant : une vraie case de Qt, qui se
    voit même décochée, se coche au clic et à la barre d'espace. Un ✔ écrit
    dans la cellule ne montrait rien une fois décoché, et le clavier ne
    cochait pas (relecture du 30/09/2026). `verrouillee` : case grisée, que
    l'on ne peut pas changer (ligne seulement informative)."""
    it = QStandardItem()
    it.setEditable(False)
    it.setCheckable(True)
    it.setCheckState(Qt.Checked if cochee else Qt.Unchecked)
    if verrouillee:
        it.setFlags(it.flags() & ~Qt.ItemIsUserCheckable & ~Qt.ItemIsEnabled)
    return it


def est_cochee(it: QStandardItem) -> bool:
    return it is not None and it.checkState() == Qt.Checked


def cocher_tout(modele, cochee: bool, colonne: int = 0):
    """« Tout cocher » / « Tout décocher », sans toucher aux cases
    verrouillées."""
    for r in range(modele.rowCount()):
        it = modele.item(r, colonne)
        if it is not None and it.flags() & Qt.ItemIsUserCheckable:
            it.setCheckState(Qt.Checked if cochee else Qt.Unchecked)


# Phrase des états vides quand le compte n'a encore AUCUNE opération (base
# neuve, nouvel utilisateur) : aucune période n'afficherait rien, il faut
# donc inviter à importer un relevé plutôt qu'à changer de période
# (analyse du 16/10/2026). Le bouton est nommé tel qu'il apparaît à gauche.
TEXTE_AUCUNE_OPERATION = (
    "Aucune opération pour l'instant.\nImportez le relevé téléchargé chez "
    "votre banque (Importer un relevé, en haut de l'écran).")


class EtatVide(QObject):
    """Phrase centrée, en gris discret, posée sur un tableau (ou un graphique)
    vide : elle dit pourquoi il est vide et comment commencer, au lieu d'une
    grille muette (charte, « État vide » ; relecture du 30/09/2026).

    `vue` : un QTableView ou un QChartView (tout ce qui a un viewport).
    Avec `suivre_modele=True`, la phrase apparaît et disparaît d'elle-même
    selon que le modèle du tableau a des lignes ; sinon, montrer()."""

    def __init__(self, vue, texte: str = "", suivre_modele: bool = True):
        super().__init__(vue)
        self.vue = vue
        self.etiquette = QLabel(texte, vue.viewport())
        self.etiquette.setObjectName("etatVide")
        self.etiquette.setAlignment(Qt.AlignCenter)
        self.etiquette.setWordWrap(True)
        self.etiquette.setStyleSheet(
            f"color:{T['texte_discret']}; background:transparent; font-size:10pt")
        # Les clics passent au tableau en dessous.
        self.etiquette.setAttribute(Qt.WA_TransparentForMouseEvents)
        vue.viewport().installEventFilter(self)
        self._placer()
        if suivre_modele:
            modele = vue.model()
            for signal in (modele.rowsInserted, modele.rowsRemoved,
                           modele.modelReset, modele.layoutChanged):
                signal.connect(self._suivre)
            self._suivre()

    def montrer(self, visible: bool, texte: Optional[str] = None):
        if texte is not None:
            self.etiquette.setText(texte)
        self.etiquette.setVisible(visible)

    def changer_texte(self, texte: str):
        self.etiquette.setText(texte)

    def _suivre(self, *_):
        self.montrer(self.vue.model().rowCount() == 0)

    def _placer(self):
        zone = self.vue.viewport().rect().adjusted(24, 16, -24, -16)
        self.etiquette.setGeometry(zone)

    def eventFilter(self, objet, evenement):
        if evenement.type() == QEvent.Resize:
            self._placer()
        return False


def colonnes_sans_coupure(table, au_contenu, etirable: int,
                          largeurs: Optional[dict] = None):
    """Règle les largeurs de colonnes d'un tableau pour qu'aucun chiffre ne
    soit coupé.

    - `au_contenu` : colonnes de dates, de montants, de nombres. Elles prennent
      toujours la largeur de ce qu'elles affichent. Réglées à la main, elles
      coupaient à 1280 px de large (« ⏱ … » au lieu de la date de valeur,
      « -16 » au lieu du total) — relecture du 30/09/2026.
    - `etirable` : la colonne de texte (le libellé, en général) qui prend la
      place restante et cède la première quand la fenêtre rétrécit.
    - `largeurs` : largeur de départ des autres colonnes, que l'utilisateur
      peut toujours changer à la souris."""
    entete = table.horizontalHeader()
    entete.setStretchLastSection(False)
    for col, largeur in (largeurs or {}).items():
        entete.setSectionResizeMode(col, QHeaderView.Interactive)
        table.setColumnWidth(col, largeur)
    for col in au_contenu:
        entete.setSectionResizeMode(col, QHeaderView.ResizeToContents)
    entete.setSectionResizeMode(etirable, QHeaderView.Stretch)


def colonnes_des_operations(table):
    """Largeurs du tableau des opérations (onglet Opérations, panneau de
    droite des Catégories, Recherche) : toutes les colonnes à la largeur de
    leur contenu, le Libellé prend le reste.

    Catégorie, Sous-catégorie et Type avaient des largeurs fixées à la main
    (170, 140, 150 px), bien plus que leur contenu le plus souvent : à la
    largeur minimale de la fenêtre, le Libellé tombait à 32 px (audit de
    design du 04/10/2026).

    Catégorie, Sous-catégorie et Type prennent la largeur de leur contenu,
    mais pas plus que PLAFOND_COLONNE_TEXTE caractères : une sous-catégorie
    longue prenait 439 px dans la Recherche globale, le Libellé tombait à
    100 px et la colonne Crédit sortait de la fenêtre (06-11-2026). Le texte
    plus long est coupé par « … » et se lit au survol. Leur largeur est
    recalculée à chaque remplissage (`ajuster_colonnes_texte`)."""
    au_contenu = (0, 1, 2, 7, 8)
    if table.model() is not None and table.model().columnCount() > 9:
        au_contenu += (9,)   # colonne Solde (onglet Opérations)
    colonnes_sans_coupure(table, au_contenu=au_contenu, etirable=3)
    entete = table.horizontalHeader()
    for col in COLONNES_TEXTE:
        entete.setSectionResizeMode(col, QHeaderView.Interactive)
    suivre_la_largeur(table)


class DelegueCategorieReunie(QStyledItemDelegate):
    """Colonne Catégorie qui montre aussi la sous-catégorie, à sa suite et
    en gris : « Logement › Internet » (essai de design moderne de l'onglet
    Opérations, 11-12-2026). La colonne Sous-catégorie est alors masquée :
    une colonne de moins, le Libellé gagne sa place.

    Le modèle ne change pas : la sous-catégorie reste dans sa colonne
    (masquée), ce qui garde le tri, l'impression, l'export et le clic qui
    déplie une opération ventilée tels quels."""

    COL_SOUS_CAT = 5
    SEPARATEUR = " › "

    def _sous_categorie(self, index) -> str:
        return index.sibling(index.row(), self.COL_SOUS_CAT).data() or ""

    def texte_complet(self, index) -> str:
        """« Catégorie › Sous-catégorie », ou la catégorie seule."""
        cat = index.data() or ""
        sc = self._sous_categorie(index)
        return f"{cat}{self.SEPARATEUR}{sc}" if sc else cat

    def infobulle(self, index) -> str:
        """Bulle d'aide de la cellule : la sienne si le modèle en donne une
        (une part de ventilation, par exemple), sinon le texte entier, qui
        peut être coupé par « … » dans la colonne."""
        propre = index.data(Qt.ToolTipRole) or ""
        # Une bulle qui ne fait que répéter la catégorie (posée pour le texte
        # coupé) cède la place au texte entier, sous-catégorie comprise.
        if not propre or propre == (index.data() or ""):
            return self.texte_complet(index)
        return propre

    @staticmethod
    def police_sous_categorie(option):
        """La police de la sous-catégorie : celle de la cellule, jamais en
        gras (sur une opération ventilée, seule l'étiquette « ✂ 2
        catégories » l'est ; en gras, la suite se faisait couper)."""
        police = type(option.font)(option.font)
        police.setBold(False)
        return police

    def paint(self, painter, option, index):
        self.initStyleOption(option, index)
        widget = option.widget
        style = widget.style() if widget is not None else None
        if style is None:
            return super().paint(painter, option, index)
        # Zone du texte : après la pastille de couleur de la catégorie.
        zone = style.subElementRect(QStyle.SE_ItemViewItemText, option, widget)
        zone = zone.adjusted(0, 0, -4, 0)
        cat = option.text
        # Fond, sélection et pastille dessinés par Qt, sans le texte.
        option.text = ""
        style.drawControl(QStyle.CE_ItemViewItem, option, painter, widget)
        selectionnee = bool(option.state & QStyle.State_Selected)
        encre = option.palette.color(
            QPalette.HighlightedText if selectionnee else QPalette.Text)
        painter.save()
        painter.setFont(option.font)
        fm = painter.fontMetrics()
        texte_cat = fm.elidedText(cat, Qt.ElideRight, zone.width())
        painter.setPen(encre)
        painter.drawText(zone, Qt.AlignVCenter | Qt.AlignLeft, texte_cat)
        sc = self._sous_categorie(index)
        reste = zone.width() - fm.horizontalAdvance(texte_cat)
        suite = self.SEPARATEUR + sc
        painter.setFont(self.police_sous_categorie(option))
        fm = painter.fontMetrics()
        if sc and reste > fm.horizontalAdvance(self.SEPARATEUR + "…"):
            # Sous-catégorie en gris (sauf sur une ligne sélectionnée, qui
            # garde la couleur de la sélection pour rester lisible).
            painter.setPen(encre if selectionnee else QColor(T["moderne_discret"]))
            z2 = QRect(zone.right() - reste + 1, zone.top(), reste, zone.height())
            painter.drawText(z2, Qt.AlignVCenter | Qt.AlignLeft,
                             fm.elidedText(suite, Qt.ElideRight, reste))
        painter.restore()

    def sizeHint(self, option, index):
        taille = super().sizeHint(option, index)
        sc = self._sous_categorie(index)
        if sc:
            self.initStyleOption(option, index)
            fm = QFontMetrics(self.police_sous_categorie(option))
            taille.setWidth(taille.width() + fm.horizontalAdvance(
                self.SEPARATEUR + sc))
        return taille

    def helpEvent(self, event, view, option, index):
        if event.type() == QEvent.ToolTip and index.isValid():
            QToolTip.showText(event.globalPos(), self.infobulle(index), view)
            return True
        return super().helpEvent(event, view, option, index)


def reunir_categorie_et_sous_categorie(table) -> None:
    """Onglet Opérations : la sous-catégorie s'affiche dans la colonne
    Catégorie, et sa propre colonne est masquée."""
    table.setItemDelegateForColumn(4, DelegueCategorieReunie(table))
    table.setColumnHidden(DelegueCategorieReunie.COL_SOUS_CAT, True)


# Catégorie, Sous-catégorie, Type : colonnes de texte plafonnées.
COLONNES_TEXTE = (4, 5, 6)
# Plafond en nombre de caractères moyens : il suit la taille du texte
# choisie (Normale, Grande…), contrairement à un nombre de pixels. La
# Catégorie a un peu plus : ses noms sont courts mais doivent se lire en
# entier (« Logement - maison » était coupé à 24, 06-11-2026).
PLAFOND_COLONNE_TEXTE = 24
PLAFONDS_PAR_COLONNE = {4: 30, 5: PLAFOND_COLONNE_TEXTE, 6: PLAFOND_COLONNE_TEXTE}
# Catégorie et sous-catégorie réunies (onglet Opérations, essai moderne) :
# la colonne porte les deux textes, elle a droit à ce qu'avaient les deux
# colonnes ensemble. À 40, elle coupait « Internet et téléphone » sur grand
# écran alors que le Libellé avait de la place en trop (11-12-2026).
PLAFOND_CATEGORIE_REUNIE = PLAFONDS_PAR_COLONNE[4] + PLAFONDS_PAR_COLONNE[5]
# À l'étroit (demi-écran, texte « Très grande »), le Libellé était écrasé
# (« Bouygues … ») pendant que la Catégorie gardait toute sa largeur
# (contrôle du 16-12-2026). Catégorie, Sous-catégorie et Type cèdent alors
# de la place, jusqu'à PLANCHER_COLONNE_TEXTE caractères, pour que le
# Libellé ait au moins LIBELLE_PLANCHER caractères (ou tout son texte s'il
# est plus court). Puis, tant que le Libellé reste coupé, la Catégorie ne
# prend pas plus de place que lui (vu en image à 1064 px : 30 caractères
# « moyens » ne montraient que « Opérateur Télécom … »). Comptés en
# caractères : ils suivent la taille du texte. Le plancher laisse lire une
# catégorie courte (« Revenus ») après sa pastille.
LIBELLE_PLANCHER = 30
PLANCHER_COLONNE_TEXTE = 14
COL_LIBELLE = 3
# Avec de la place, le plafond coupait quand même une sous-catégorie longue
# (« Boulangeries-… » dans l'écran Catégories, même en grand : contrôle du
# 16-12-2026). Une fois que le Libellé a LIBELLE_CONFORT caractères (ou tout
# son texte), la place de reste rend d'abord leur texte entier aux colonnes
# coupées par le plafond ; le Libellé prend ensuite ce qui reste.
LIBELLE_CONFORT = 45


def ajuster_colonnes_texte(table):
    """Largeur de Catégorie, Sous-catégorie et Type : celle de leur contenu,
    plafonnée (voir colonnes_des_operations), et réduite à l'étroit pour
    laisser au Libellé de quoi se lire. Sans effet sur un tableau qui n'a
    pas ces colonnes en mode Interactive. Rappelée à chaque remplissage et
    à chaque changement de largeur du tableau."""
    entete = table.horizontalHeader()
    if table.model() is None or table.model().columnCount() <= max(COLONNES_TEXTE):
        return
    caractere = table.fontMetrics().averageCharWidth()
    reunie = table.isColumnHidden(DelegueCategorieReunie.COL_SOUS_CAT)
    largeurs = {}
    voulus = {}
    for col in COLONNES_TEXTE:
        if (entete.sectionResizeMode(col) != QHeaderView.Interactive
                or table.isColumnHidden(col)):
            continue
        plafond = caractere * PLAFONDS_PAR_COLONNE[col]
        if col == 4 and reunie:
            plafond = caractere * PLAFOND_CATEGORIE_REUNIE
        voulu = max(table.sizeHintForColumn(col), entete.sectionSizeHint(col))
        voulus[col] = voulu
        largeurs[col] = min(voulu, plafond)
    if largeurs and entete.sectionResizeMode(COL_LIBELLE) == QHeaderView.Stretch:
        _ceder_au_libelle(table, largeurs, caractere)
        _rendre_la_place(table, largeurs, voulus, caractere)
    for col, largeur in largeurs.items():
        table.setColumnWidth(col, largeur)


def _ceder_au_libelle(table, largeurs: dict, caractere: int) -> None:
    """Réduit `largeurs` (colonnes de texte) quand la place manque au
    Libellé, en deux temps :
    1. chaque colonne cède en proportion de ce qu'elle a au-dessus de son
       plancher, jusqu'à ce que le Libellé ait LIBELLE_PLANCHER caractères ;
    2. tant que le Libellé reste coupé, la Catégorie ne dépasse pas sa
       largeur : la place qu'ils se partagent va pour moitié à chacun, ou
       au Libellé ce qu'il lui faut s'il lui en faut moins."""
    entete = table.horizontalHeader()
    dispo = table.viewport().width()
    if dispo <= 0:
        return
    plancher = caractere * PLANCHER_COLONNE_TEXTE
    autres = sum(entete.sectionSize(c) for c in range(entete.count())
                 if c != COL_LIBELLE and c not in largeurs
                 and not table.isColumnHidden(c))
    tout_le_libelle = max(table.sizeHintForColumn(COL_LIBELLE),
                          entete.sectionSizeHint(COL_LIBELLE))
    # 1. Le plancher du Libellé.
    manque = (min(tout_le_libelle, caractere * LIBELLE_PLANCHER)
              - (dispo - autres - sum(largeurs.values())))
    if manque > 0:
        cedable = {c: max(0, l - plancher) for c, l in largeurs.items()}
        total = sum(cedable.values())
        if total > 0:
            part = min(1.0, manque / total)
            for c in largeurs:
                largeurs[c] -= int(round(cedable[c] * part))
    # 2. La Catégorie ne dépasse pas un Libellé coupé.
    col_cat = 4
    if col_cat not in largeurs:
        return
    pour_les_deux = (dispo - autres
                     - sum(l for c, l in largeurs.items() if c != col_cat))
    libelle = pour_les_deux - largeurs[col_cat]
    if libelle >= tout_le_libelle or largeurs[col_cat] <= libelle:
        return
    cat = max(pour_les_deux - tout_le_libelle, pour_les_deux // 2)
    largeurs[col_cat] = max(plancher, min(largeurs[col_cat], cat))


def _rendre_la_place(table, largeurs: dict, voulus: dict,
                     caractere: int) -> None:
    """Avec de la place de reste, une fois le Libellé à son aise
    (LIBELLE_CONFORT caractères, ou tout son texte), les colonnes coupées
    par leur plafond retrouvent leur texte entier, de gauche à droite."""
    entete = table.horizontalHeader()
    dispo = table.viewport().width()
    if dispo <= 0:
        return
    autres = sum(entete.sectionSize(c) for c in range(entete.count())
                 if c != COL_LIBELLE and c not in largeurs
                 and not table.isColumnHidden(c))
    tout_le_libelle = max(table.sizeHintForColumn(COL_LIBELLE),
                          entete.sectionSizeHint(COL_LIBELLE))
    reste = (dispo - autres - sum(largeurs.values())
             - min(tout_le_libelle, caractere * LIBELLE_CONFORT))
    for col in sorted(largeurs):
        if reste <= 0:
            return
        ajout = min(reste, max(0, voulus[col] - largeurs[col]))
        largeurs[col] += ajout
        reste -= ajout


class _SuitLaLargeur(QObject):
    """Rappelle ajuster_colonnes_texte quand le tableau change de largeur
    (fenêtre agrandie ou mise en demi-écran)."""

    def eventFilter(self, objet, evenement):
        if evenement.type() == QEvent.Resize:
            ajuster_colonnes_texte(self.parent())
        return False


def suivre_la_largeur(table) -> None:
    """Pose une seule fois le rappel de _SuitLaLargeur. Sur la zone visible
    du tableau, et non sur le tableau : elle est redimensionnée après lui,
    c'est sa nouvelle largeur qu'il faut lire."""
    if getattr(table, "_suit_la_largeur", None) is None:
        table._suit_la_largeur = _SuitLaLargeur(table)
        table.viewport().installEventFilter(table._suit_la_largeur)


def charger_en_conservant_le_tri(table, model, transactions: list[dict]):
    """Recharge le tableau sans perdre la colonne de tri choisie.

    Remplir un modèle ne rejoue pas le tri : les nouvelles lignes arriveraient
    dans leur ordre d'insertion. Couper puis rétablir le tri le réapplique
    (setSortingEnabled relance un tri sur la colonne courante)."""
    table.setSortingEnabled(False)
    model.load(transactions)
    table.setSortingEnabled(True)
    ajuster_colonnes_texte(table)


def clic_deplie(table, model, index, lignes: list[dict]) -> bool:
    """Clic sur la catégorie d'une opération ventilée : montre ou cache ses
    parts. Commun à toutes les listes d'opérations (Opérations, Recherche
    globale). `lignes` : les opérations affichées. Renvoie True si le clic a
    servi à déplier ou replier.

    La liste est remplie de nouveau sans relire la base ; la position de
    défilement et l'opération choisie sont gardées."""
    if not model.depliable or not index.isValid() or index.column() != 4:
        return False
    item = model.item(index.row(), 0)
    if item is None or item.data(PART_ROLE):
        return False
    tx_id = item.data(Qt.UserRole)
    t = next((t for t in lignes if t["id"] == tx_id), None)
    if t is None or not t.get("_parts"):
        return False
    model.basculer_depli(tx_id)
    barre = table.verticalScrollBar()
    position = barre.value()
    charger_en_conservant_le_tri(table, model, lignes)
    barre.setValue(position)
    for r in range(model.rowCount()):
        it = model.item(r, 0)
        if it.data(Qt.UserRole) == tx_id and not it.data(PART_ROLE):
            table.selectRow(r)
            if tx_id in model.deplies:
                _montrer_les_parts(table, model, r)
            break
    return True


def _montrer_les_parts(table, model, ligne_mere: int) -> None:
    """Fait défiler juste ce qu'il faut pour voir les parts qu'on vient
    d'ouvrir : en bas de la liste, elles restaient hors de vue. Rien ne bouge
    si elles sont déjà visibles, et l'opération reste toujours à l'écran."""
    derniere = ligne_mere
    while (derniere + 1 < model.rowCount()
           and model.item(derniere + 1, 0).data(PART_ROLE)):
        derniere += 1
    table.scrollTo(model.index(derniere, 4))
    # Très petite fenêtre : l'opération elle-même prime sur sa dernière part.
    table.scrollTo(model.index(ligne_mere, 4))


class TxTableModel(QStandardItemModel):
    """Modèle des opérations. Colonnes : P, Date, Libellé, Catégorie, Sous-cat,
    Type, Débit, Crédit."""

    HEADERS = ["P", "Date opér.", "Date valeur", "Libellé", "Catégorie",
               "Sous-catégorie", "Type", "Débit", "Crédit"]
    # Onglet Opérations seulement : une colonne de plus, le solde du compte
    # après chaque opération (Recherche et Catégories gardent leurs 9 colonnes).
    HEADERS_SOLDE = HEADERS + ["Solde"]
    COL_SOLDE = 9

    # Colonnes des deux dates, pour que les vues placent le tri initial sur
    # celle qui correspond au mode d'affichage choisi.
    COL_DATE_OP = 1
    COL_DATE_VALEUR = 2

    def __init__(self, parent=None, avec_solde: bool = False):
        self.avec_solde = avec_solde
        entetes = self.HEADERS_SOLDE if avec_solde else self.HEADERS
        super().__init__(0, len(entetes), parent)
        self.setHorizontalHeaderLabels(entetes)
        self.horizontalHeaderItem(0).setToolTip(AIDE_POINTAGE)
        self.setSortRole(SORT_ROLE)
        self.tx_data = []  # liste des dicts en parallèle
        # Opérations ventilées : la vue qui le permet (onglet Opérations) met
        # `depliable` à vrai ; un clic montre alors les parts sous l'opération.
        # `deplies` garde les identifiants des opérations ouvertes.
        self.depliable = False
        self.deplies: set = set()

    def load(self, transactions: list[dict]):
        self.tx_data = transactions
        self.setRowCount(0)
        for tx in transactions:
            self._append_row(tx)
            if self.depliable and tx.get("_parts") and tx["id"] in self.deplies:
                self._append_parts(tx)

    def basculer_depli(self, tx_id: str) -> None:
        """Ouvre ou referme les parts d'une opération ventilée."""
        if tx_id in self.deplies:
            self.deplies.discard(tx_id)
        else:
            self.deplies.add(tx_id)

    def _append_parts(self, tx: dict):
        """Une ligne par part, juste sous l'opération.

        Chaque cellule reprend la valeur de TRI de l'opération : à valeurs
        égales, le tri de Qt garde l'ordre d'arrivée, donc les parts restent
        collées sous leur opération quelle que soit la colonne triée."""
        n_cols = self.columnCount()
        tris = [self.item(self.rowCount() - 1, c).data(SORT_ROLE)
                for c in range(n_cols)]
        # Police bleu nuit (demande du 21-11-2026) : les parts se distinguent
        # d'un coup d'œil des opérations, grises une fois pointées.
        encre = QBrush(QColor(T["bleu_nuit"]))
        # Gris pâle de la version moderne (ivoire « carte » avant) : l'ivoire
        # faisait la seule tache beige dans la carte blanche (11-12-2026).
        fond = QBrush(QColor(T["moderne_piste"]))
        for p in tx["_parts"]:
            montant = p.get("montant", 0) or 0
            textes = ["", "", "", "    ↳ " + (p.get("note") or "part"),
                      p.get("categorie", ""), p.get("sous_cat", ""), "",
                      fmt_euro(montant) if montant < 0 else "",
                      fmt_euro(montant) if montant > 0 else ""]
            textes += [""] * (n_cols - len(textes))   # colonne Solde
            items = []
            for c, (texte, tri) in enumerate(zip(textes, tris)):
                it = QStandardItem(texte)
                it.setEditable(False)
                it.setData(tx["id"], Qt.UserRole)      # l'opération mère
                it.setData(tri, SORT_ROLE)
                it.setData(True, PART_ROLE)
                it.setForeground(encre)
                it.setBackground(fond)
                if c == 4:
                    it.setToolTip("Une part de l'opération au-dessus.\n"
                                  "Double-clic (ou clic droit › Ventiler…) pour la modifier.")
                items.append(it)
            self.appendRow(items)

    def _append_row(self, tx: dict):
        pointee = bool(tx.get("pointee"))
        # Échéance saisie d'avance, pas encore passée en banque : elle mérite
        # un symbole à elle, pour ne pas la confondre avec une opération réelle
        # simplement pas encore pointée.
        prevue = bool(tx.get("prevue")) and not pointee
        date_op = tx.get("date", "")
        date_val = tx.get("date_valeur") or date_op
        is_deferred = date_val and date_val != date_op
        # Le numéro d'un chèque s'affiche dans la colonne Type (« Cheque
        # n° 1234567 ») plutôt que dans une colonne à lui : une colonne de plus
        # élargirait la fenêtre, qui doit tenir en moitié d'écran.
        num = numero_cheque(tx)
        texte_type = type_affiche(tx.get("type")) + (f" n° {num}" if num else "")
        # Opération ventilée : « ✂ 2 catégories », court pour n'être jamais
        # coupé par « … » à 1 280 px ; le détail des parts est au survol.
        parts = tx.get("_parts") or []
        if parts:
            n_cats = len(dict.fromkeys(p["categorie"] for p in parts))
            texte_cat = "✂ " + pluriel(n_cats, "catégorie", "catégories")
            # Sous-catégorie de la PREMIÈRE part (celle qui prend le reste du
            # montant) : toujours à jour avec les parts, contrairement à
            # celle d'avant la ventilation (demande de l'auteur, 04-12-2026).
            texte_sc = parts[0].get("sous_cat", "") or ""
            # Première part sans sous-catégorie : celle de l'opération
            # elle-même (un ticket de supermarché reste « Hyper/supermarche »).
            sc_de_l_operation = not texte_sc and bool(tx.get("sous_cat"))
            if sc_de_l_operation:
                texte_sc = tx.get("sous_cat", "")
            # Flèche : ▸ replié, ▾ déplié (seulement là où le clic déplie).
            if self.depliable:
                fleche = "▾ " if tx.get("id") in self.deplies else "▸ "
            else:
                fleche = ""
        else:
            texte_cat = tx.get("categorie", "")
            texte_sc = tx.get("sous_cat", "")
        items = [
            QStandardItem("✔" if pointee else ("⏳" if prevue else "○")),
            QStandardItem(fmt_date_fr(date_op)),
            QStandardItem(("⏱ " if is_deferred else "") + fmt_date_fr(date_val)),
            # 📎 devant le libellé : une facture est jointe à cette opération
            # (pas de colonne de plus, la fenêtre doit tenir en moitié d'écran).
            QStandardItem(("📎 " if tx.get("a_pieces") else "")
                          + tx.get("libelle", "")),
            QStandardItem((fleche if parts else "") + texte_cat),
            QStandardItem(texte_sc),
            QStandardItem(texte_type),
            QStandardItem(fmt_euro(tx["montant"]) if tx.get("montant", 0) < 0 else ""),
            QStandardItem(fmt_euro(tx["montant"]) if tx.get("montant", 0) > 0 else ""),
        ]
        solde = tx.get("solde_courant")   # None : exclue, ou avant le départ
        if self.avec_solde:
            items.append(QStandardItem("" if solde is None else fmt_euro(solde)))
        # Valeur de tri de chaque colonne : les dates au format ISO (triables
        # tels quels), les montants en nombre, le texte sans accents ni casse.
        montant = tx.get("montant", 0) or 0
        # À date égale, les deux colonnes de date départagent les lignes comme
        # le calcul du Solde (soldes_courants : date, autre date, identifiant).
        # Sinon le tableau gardait l'ordre de la base et la colonne Solde ne se
        # lisait plus de ligne en ligne (19-11-2026).
        ident = str(tx.get("id", ""))
        valeurs_tri = [
            1 if pointee else 0,
            f"{date_op}|{date_op}|{ident}",
            f"{date_val}|{date_op}|{ident}",
            deaccent(tx.get("libelle", "")),
            deaccent(texte_cat.removeprefix("✂ ")),
            deaccent(texte_sc),
            deaccent(tx.get("type", "")),
            montant if montant < 0 else 0.0,   # colonne Débit
            montant if montant > 0 else 0.0,   # colonne Crédit
        ]
        if self.avec_solde:
            valeurs_tri.append(solde if solde is not None else float("-inf"))
        for it, tri in zip(items, valeurs_tri):
            it.setEditable(False)
            it.setData(tx["id"], Qt.UserRole)
            it.setData(tri, SORT_ROLE)
            if pointee:
                # Gris foncé (texte_grise, 7 pour 1 en clair) et non gris pâle : une
                # opération pointée doit se distinguer des autres sans
                # devenir pénible à lire — et sur une base tenue à jour,
                # elles sont l'immense majorité des lignes.
                it.setForeground(QBrush(QColor(T["texte_grise"])))

        if parts:
            # Étiquette bien visible (demande du 21-11-2026) : on repère une
            # opération ventilée d'un coup d'œil, même pointée (texte gris).
            # Fond bleuté et texte bleu nuit en gras, couleurs de la charte.
            items[4].setBackground(QBrush(QColor(T["entete_bas"])))
            items[4].setForeground(QBrush(QColor(T["bleu_nuit"])))
            police = items[4].font()
            police.setBold(True)
            items[4].setFont(police)
            lignes = []
            for p in parts:
                nom = p["categorie"] + (f" — {p['sous_cat']}" if p.get("sous_cat") else "")
                lignes.append(f"{nom} : {fmt_euro(p['montant'])}")
            items[4].setToolTip("Opération ventilée entre plusieurs catégories :\n"
                                + "\n".join(lignes)
                                + ("\n\nClic : montrer ou cacher les parts."
                                   if self.depliable else "")
                                + "\n\nClic droit › Ventiler… pour modifier.")
            if items[5].text():
                origine = (
                    "Sous-catégorie de l'opération (la première part, "
                    f"{parts[0]['categorie']}, n'en a pas)."
                    if sc_de_l_operation else
                    f"Sous-catégorie de la première part ({parts[0]['categorie']}).")
                items[5].setToolTip(
                    f"{items[5].text()}\n\n{origine}\n"
                    "Les autres parts sont au survol de la colonne Catégorie.")

        # Couleur P
        if pointee:
            items[0].setForeground(QBrush(QColor(T["credit"])))
            items[0].setBackground(QBrush(QColor(T["pointe_fond"])))
        elif prevue:
            items[0].setForeground(QBrush(QColor(T["avertissement"])))
            items[0].setToolTip(
                "Échéance prévue : pas encore passée en banque.\n"
                "Elle sera complétée automatiquement à l'import du relevé.\n\n"
                + AIDE_POINTAGE)
        else:
            items[0].setForeground(QBrush(QColor(T["texte_discret"])))
        if not prevue:
            items[0].setToolTip(AIDE_POINTAGE)
        items[0].setTextAlignment(Qt.AlignCenter)

        # Date valeur en orange si différée (débit différé)
        if is_deferred:
            items[2].setForeground(QBrush(QColor(T["avertissement"])))
            items[2].setToolTip("Débit différé : la banque débitera à cette date")
        else:
            # Même remarque : #999 sur blanc rendait la date de valeur
            # presque illisible, alors qu'elle sert au rapprochement.
            items[2].setForeground(QBrush(QColor(T["texte_grise"])))

        # Numéro de chèque en bulle d'aide : la colonne Type est étroite et
        # peut couper un long numéro.
        if num:
            items[6].setToolTip(f"Chèque n° {num}")

        # Libellé, catégorie et sous-catégorie peuvent être coupés par « … »
        # (colonnes plafonnées) : leur texte entier au survol.
        for col in (3, 4, 5):
            # Catégorie et sous-catégorie d'une opération ventilée ont déjà
            # leur bulle, plus complète (le détail des parts, la première part).
            if items[col].text() and not (col in (4, 5) and parts):
                items[col].setToolTip(items[col].text())

        # Pastille de la couleur de la catégorie, devant son nom (qui garde la
        # couleur de texte de la ligne : noir, ou gris foncé si pointée).
        # Pas de pastille pour une opération ventilée : celle de la catégorie
        # d'origine laisserait croire que tout le montant y est rangé.
        if tx.get("categorie") and not parts:
            items[4].setIcon(pastille_categorie(tx["categorie"]))

        # Alignement des montants à droite
        items[7].setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        items[8].setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        items[7].setForeground(QBrush(QColor(T["debit"])))
        items[8].setForeground(QBrush(QColor(T["credit"])))
        if self.avec_solde:
            items[9].setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            # Le signe ne porte pas seul le sens : le solde négatif est en
            # plus coloré comme un débit.
            if solde is not None and solde < 0:
                items[9].setForeground(QBrush(QColor(T["debit"])))

        self.appendRow(items)
