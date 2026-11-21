"""Modèle de table des transactions."""

from typing import Optional

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtGui import (
    QColor, QStandardItemModel, QStandardItem, QBrush, QIcon, QPainter,
    QPixmap,
)
from PySide6.QtWidgets import QHeaderView, QLabel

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


# Catégorie, Sous-catégorie, Type : colonnes de texte plafonnées.
COLONNES_TEXTE = (4, 5, 6)
# Plafond en nombre de caractères moyens : il suit la taille du texte
# choisie (Normale, Grande…), contrairement à un nombre de pixels. La
# Catégorie a un peu plus : ses noms sont courts mais doivent se lire en
# entier (« Logement - maison » était coupé à 24, 06-11-2026).
PLAFOND_COLONNE_TEXTE = 24
PLAFONDS_PAR_COLONNE = {4: 30, 5: PLAFOND_COLONNE_TEXTE, 6: PLAFOND_COLONNE_TEXTE}


def ajuster_colonnes_texte(table):
    """Largeur de Catégorie, Sous-catégorie et Type : celle de leur contenu,
    plafonnée (voir colonnes_des_operations). Sans effet sur un tableau qui
    n'a pas ces colonnes en mode Interactive."""
    entete = table.horizontalHeader()
    if table.model() is None or table.model().columnCount() <= max(COLONNES_TEXTE):
        return
    caractere = table.fontMetrics().averageCharWidth()
    for col in COLONNES_TEXTE:
        if entete.sectionResizeMode(col) != QHeaderView.Interactive:
            continue
        plafond = caractere * PLAFONDS_PAR_COLONNE[col]
        voulu = max(table.sizeHintForColumn(col), entete.sectionSizeHint(col))
        table.setColumnWidth(col, min(voulu, plafond))


def charger_en_conservant_le_tri(table, model, transactions: list[dict]):
    """Recharge le tableau sans perdre la colonne de tri choisie.

    Remplir un modèle ne rejoue pas le tri : les nouvelles lignes arriveraient
    dans leur ordre d'insertion. Couper puis rétablir le tri le réapplique
    (setSortingEnabled relance un tri sur la colonne courante)."""
    table.setSortingEnabled(False)
    model.load(transactions)
    table.setSortingEnabled(True)
    ajuster_colonnes_texte(table)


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

    def load(self, transactions: list[dict]):
        self.tx_data = transactions
        self.setRowCount(0)
        for tx in transactions:
            self._append_row(tx)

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
        items = [
            QStandardItem("✔" if pointee else ("⏳" if prevue else "○")),
            QStandardItem(fmt_date_fr(date_op)),
            QStandardItem(("⏱ " if is_deferred else "") + fmt_date_fr(date_val)),
            # 📎 devant le libellé : une facture est jointe à cette opération
            # (pas de colonne de plus, la fenêtre doit tenir en moitié d'écran).
            QStandardItem(("📎 " if tx.get("a_pieces") else "")
                          + tx.get("libelle", "")),
            QStandardItem(tx.get("categorie", "")),
            QStandardItem(tx.get("sous_cat", "")),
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
            deaccent(tx.get("categorie", "")),
            deaccent(tx.get("sous_cat", "")),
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
            if items[col].text():
                items[col].setToolTip(items[col].text())

        # Pastille de la couleur de la catégorie, devant son nom (qui garde la
        # couleur de texte de la ligne : noir, ou gris foncé si pointée).
        if tx.get("categorie"):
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
