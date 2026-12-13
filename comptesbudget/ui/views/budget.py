"""Vue Budget (barres de progression)."""


from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import (
    QColor, QStandardItemModel, QStandardItem, QBrush,
)
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame,
    QPushButton, QLabel, QTableView, QAbstractItemView,
)

from ...constants import SEUIL_BUDGET_PROCHE
from ...theme import T
from ...utils import (
    deaccent, depense_nette_par_categorie, fmt_euro, fmt_euro_signe, in_period,
)
from ...database import Database
from ..models import (
    TEXTE_AUCUNE_OPERATION, EtatVide, cellule_categorie, colonnes_sans_coupure,
)

# Tableau vide alors que le compte a des opérations hors de la période.
TEXTE_PERIODE_VIDE = (
    "Aucun budget ni dépense sur cette période.\nPour fixer un budget "
    "mensuel à une catégorie : « ➕ Ajouter un budget… », en haut ; "
    "ou choisissez une autre période avec les flèches ‹ ›.")
from ..widgets import demander_choix, demander_montant


class JaugeBudget(QWidget):
    """Barre fine et arrondie d'un budget, le pourcentage écrit à sa droite.

    Essai de design moderne (11-12-2026) : elle remplace la grosse barre
    pleine (QProgressBar) qui portait le chiffre en son milieu. À côté de la
    barre, le chiffre se lit toujours sur le blanc de la carte, et la barre
    peut prendre des couleurs vives, en sombre aussi. Le pourcentage change
    de couleur avec l'état : orange quand le budget est proche de sa limite,
    rouge et gras quand il est dépassé ; on le voit sans regarder la barre.

    `ratio` : pourcentage dépensé (130 pour 130 %) ; `budget` : budget de la
    période (0 : pas de budget, un simple tiret)."""

    def __init__(self, ratio: float, budget: float, parent=None):
        super().__init__(parent)
        # Fond transparent : la ligne alternée et la sélection restent
        # visibles derrière la jauge.
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setStyleSheet("background: transparent")
        ligne = QHBoxLayout(self)
        ligne.setContentsMargins(10, 0, 10, 0)
        ligne.setSpacing(10)

        # La piste grise et sa partie remplie : des étirements de la mise
        # en page, sur 1000, comme la répartition du Bilan (pas de dessin).
        self.piste = QFrame()
        self.piste.setObjectName("pisteBudget")
        self.piste.setFixedHeight(8)
        self.piste.setStyleSheet(
            f"QFrame#pisteBudget {{ background: {T['moderne_piste']}; "
            "border-radius: 4px; }")
        dans_piste = QHBoxLayout(self.piste)
        dans_piste.setContentsMargins(0, 0, 0, 0)
        dans_piste.setSpacing(0)
        self.plein = QFrame()
        self.plein.setObjectName("pleinBudget")
        dans_piste.addWidget(self.plein)

        self.etiquette = QLabel()
        self.etiquette.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        # Largeur de « 888 % » : les chiffres s'alignent d'une ligne à
        # l'autre, et les barres ont toutes la même longueur.
        self.etiquette.setMinimumWidth(
            self.etiquette.fontMetrics().horizontalAdvance("888\xa0%"))

        if not budget:
            self.etat = "sans_budget"
            self._longueur = 0.0
            self.etiquette.setText("—")
            self._encre, self._gras = T["moderne_discret"], 400
            self.choisie(False)
            self.piste.setVisible(False)
            ligne.addStretch(1)
            ligne.addWidget(self.piste)
            ligne.addWidget(self.etiquette)
            return

        if ratio >= 100:
            self.etat, couleur, encre, gras = (
                "depasse", T["moderne_jauge_depasse"], T["debit"], 600)
        elif ratio >= SEUIL_BUDGET_PROCHE:
            self.etat, couleur, encre, gras = (
                "proche", T["moderne_jauge_proche"], T["avertissement"], 600)
        else:
            self.etat, couleur, encre, gras = (
                "ok", T["moderne_jauge_ok"], T["moderne_titre"], 400)
        self.plein.setStyleSheet(
            f"QFrame#pleinBudget {{ background: {couleur}; "
            "border-radius: 4px; }")
        # Un budget dépassé remplit la barre, pas plus.
        self._longueur = max(0.0, min(ratio, 100.0)) / 100
        part = round(self._longueur * 1000)
        dans_piste.setStretch(0, part)
        if part == 0:
            self.plein.setVisible(False)     # 0 % : la piste seule
        if part < 1000:
            dans_piste.addStretch(1000 - part)
        # « 89 % » avec son espace (insécable), comme partout ailleurs.
        self.etiquette.setText(f"{ratio:.0f}\xa0%")
        self._encre, self._gras = encre, gras
        self.choisie(False)
        ligne.addWidget(self.piste, 1)
        ligne.addWidget(self.etiquette)

    def choisie(self, oui: bool) -> None:
        """Ligne choisie ou non : sur le bleu de la sélection, le chiffre
        passe dans la couleur du texte sélectionné (le « 130 % » rouge ne
        s'y lisait pas, vu sur l'aperçu du 11-12-2026)."""
        encre = T["texte_selection"] if oui else self._encre
        self.etiquette.setStyleSheet(
            f"color: {encre}; font-weight: {self._gras}; "
            "background: transparent")

    def texte(self) -> str:
        """Le pourcentage affiché (« 75 % »), ou « — » sans budget."""
        return self.etiquette.text()

    def longueur(self) -> float:
        """Part remplie de la barre, de 0 à 1."""
        return self._longueur


class BudgetView(QWidget):
    budget_changed = Signal()

    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.period = "all"
        # Posé par la fenêtre principale quand le sélecteur « Date » change,
        # mais le Budget ne s'en sert pas : voir _eff_date.
        self.date_mode = "valeur"
        v = QVBoxLayout(self); v.setContentsMargins(8, 8, 8, 8)

        info = QLabel(
            "Définissez un budget mensuel par catégorie. La barre de progression montre le pourcentage "
            "dépensé pour la période sélectionnée (rapporté au nombre de mois). "
            "Les dépenses sont comptées à leur date d'achat : un achat par carte reste dans le mois "
            "où vous l'avez fait, même si la banque le débite le mois suivant."
        )
        info.setWordWrap(True); info.setStyleSheet(f"color:{T['texte_secondaire']}; padding:6px")
        v.addWidget(info)

        # Bouton au-dessus du tableau, comme dans les autres onglets
        # (relecture de design du 01/10/2026 : il était en bas).
        # Deux boutons distincts (audit indépendant du 04-11-2026, U03) : le
        # seul « Définir / modifier » reprenait la ligne choisie, et budgéter
        # une autre catégorie demandait d'abord de cliquer dans le vide.
        h = QHBoxLayout()
        self.btn_ajouter = QPushButton("➕ Ajouter un budget…")
        self.btn_ajouter.setToolTip(
            "Donne un budget mensuel à une catégorie, même absente du "
            "tableau.")
        self.btn_ajouter.clicked.connect(self._ajouter_budget)
        h.addWidget(self.btn_ajouter)
        self.btn_edit = QPushButton("✏️ Modifier le budget…")
        self.btn_edit.setToolTip(
            "Modifie le budget de la catégorie choisie dans le tableau.\n"
            "Aussi : double-clic sur la ligne.")
        self.btn_edit.setEnabled(False)   # actif dès qu'une ligne est choisie
        self.btn_edit.clicked.connect(self._edit_budget)
        h.addWidget(self.btn_edit)
        h.addStretch()
        v.addLayout(h)

        self.table = QTableView()
        self.model = QStandardItemModel(0, 5, self)
        self.model.setHorizontalHeaderLabels(
            ["Catégorie", "Budget mensuel", "Dépensé", "Progression", "Reste / Dépassement"])
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self._edit_budget)
        self.table.selectionModel().currentRowChanged.connect(
            lambda courant, _avant: self.btn_edit.setEnabled(
                courant.isValid()))
        # Les jauges suivent la sélection (chiffre lisible sur le bleu).
        self.table.selectionModel().selectionChanged.connect(
            lambda *_: self._jauges_suivent_la_selection())
        # Tri par clic. Les barres de progression sont des widgets posés dans
        # les cellules : un tri fait par Qt déplacerait les lignes en laissant
        # les barres sur place. On trie donc nous-mêmes les données et on
        # reconstruit le tableau (refresh) à chaque clic sur un en-tête.
        entete = self.table.horizontalHeader()
        entete.setSectionsClickable(True)
        entete.setSortIndicatorShown(True)
        entete.setSortIndicator(0, Qt.AscendingOrder)
        entete.sortIndicatorChanged.connect(lambda *_: self.refresh())
        # Une colonne de texte prend la place restante, les chiffres la
        # largeur de leur contenu : réglées toutes à la main, l'en-tête
        # s'arrêtait avant le bord (relecture de design du 01/10/2026).
        # Ici, c'est la barre de progression qui s'élargit : une colonne
        # Catégorie étirée éloignait les noms de leurs montants.
        colonnes_sans_coupure(self.table, au_contenu=(1, 2, 4), etirable=3,
                              largeurs={0: 220})

        # Essai de design moderne (11-12-2026) : fond gris pâle, tableau
        # posé dans une carte blanche aux coins arrondis, sans quadrillage,
        # comme le Bilan et les Opérations.
        self.setObjectName("budgetModerne")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(
            f"QWidget#budgetModerne {{ background: {T['moderne_fond']}; }}")
        v.setContentsMargins(12, 10, 12, 10)
        v.setSpacing(10)
        info.setStyleSheet(f"color:{T['moderne_discret']}; padding:0px 2px")
        self.carte = QFrame()
        self.carte.setObjectName("carteBudget")
        self.carte.setStyleSheet(
            f"QFrame#carteBudget {{ background: {T['moderne_carte']}; "
            f"border: 1px solid {T['moderne_bord']}; border-radius: 12px; }}")
        dans_carte = QVBoxLayout(self.carte)
        # Un pixel sur les côtés : le trait de la carte reste visible ; en
        # bas, un peu plus, pour que l'arrondi ne soit pas mangé.
        dans_carte.setContentsMargins(1, 6, 1, 10)
        dans_carte.setSpacing(0)
        self.table.setShowGrid(False)
        self.table.setFrameShape(QFrame.NoFrame)
        # Lignes un peu plus hautes : le tableau respire autour des barres.
        self.table.verticalHeader().setDefaultSectionSize(34)
        # En-têtes gris, sans relief, soulignés d'un trait fin.
        self.table.setStyleSheet(
            f"QTableView {{ background: {T['moderne_carte']}; "
            f"alternate-background-color: {T['moderne_fond']}; border: none; }}"
            f"QHeaderView::section {{ background: {T['moderne_carte']}; "
            f"color: {T['moderne_discret']}; border: none; "
            f"border-bottom: 1px solid {T['moderne_bord']}; padding: 5px 2px; }}")
        dans_carte.addWidget(self.table, 1)
        v.addWidget(self.carte, 1)
        # Texte posé à chaque refresh : base vide ou période vide.
        self.etat_vide = EtatVide(self.table, TEXTE_PERIODE_VIDE)


    def _eff_date(self, t: dict) -> str:
        """Date utilisée pour la période affichée : TOUJOURS la date d'achat,
        quel que soit le sélecteur « Date » de la barre du haut.

        Un budget répond à « qu'ai-je dépensé ce mois-ci ? », pas à « qu'a
        prélevé la banque ? ». Les deux ne se confondent que sur une carte à
        débit immédiat : sur une carte à débit différé, tout le lot du mois
        part le 4 du mois suivant et faisait déborder les budgets du mois
        d'après (le 07/09/2026 : « Restaurants & Sorties 147 % » pour un mois
        sans un seul restaurant). Le sélecteur reste maître ailleurs — Bilan et
        Opérations, où l'on regarde le solde du compte, pas la dépense."""
        return t.get("date", "")

    def _month_count(self, txs: list[dict]) -> int:
        """Nombre de mois couverts par la période (pour rapporter le budget
        mensuel). Pour une année — même l'année en cours — on compte les mois
        qui ont réellement des opérations : en juillet, le budget annuel vaut
        7 mois de budget, pas 12."""
        if self.period == "all" or len(self.period) == 4:
            months = {self._eff_date(t)[:7] for t in txs
                      if self._eff_date(t) and in_period(self._eff_date(t), self.period)}
            return max(1, len(months))
        return 1

    def refresh(self):
        budgets = self.db.list_budgets()
        # Ventilations dépliées : chaque part compte dans sa catégorie.
        txs = self.db.list_tx_deplie()
        # Compte sans aucune opération : inviter à importer, pas à changer
        # de période (analyse du 16/10/2026).
        self.etat_vide.changer_texte(
            TEXTE_AUCUNE_OPERATION if not txs else TEXTE_PERIODE_VIDE)
        # Dépensé par catégorie : achats moins remboursements (jamais sous
        # zéro) — un achat de 60 € remboursé 30 € a coûté 30 € (choix
        # de l'auteur après l'audit du 23/09/2026).
        spent = depense_nette_par_categorie(
            [t for t in txs if in_period(self._eff_date(t), self.period)])

        cats = sorted(set(list(budgets.keys()) + list(spent.keys())))
        n_months = self._month_count(txs)

        # Tri demandé par l'utilisateur (clic sur un en-tête) : on classe les
        # catégories AVANT de construire les lignes, pour que les barres de
        # progression restent en face de la bonne ligne.
        entete = self.table.horizontalHeader()
        colonne, ordre = entete.sortIndicatorSection(), entete.sortIndicatorOrder()

        def cle(cat: str):
            budget = budgets.get(cat, 0)
            dep = spent.get(cat, 0)
            budget_p = budget * n_months
            if colonne == 1:
                return budget
            if colonne == 2:
                return dep
            if colonne == 3:                     # progression
                return (dep / budget_p * 100) if budget_p > 0 else -1
            if colonne == 4:                     # reste / dépassement
                return budget_p - dep if budget else float("inf")
            return deaccent(cat)

        cats.sort(key=cle, reverse=(ordre == Qt.DescendingOrder))

        self.model.setRowCount(0)
        for i, cat in enumerate(cats):
            budget = budgets.get(cat, 0)
            dep = spent.get(cat, 0)
            budget_periode = budget * n_months  # cumulé
            ratio = (dep / budget_periode * 100) if budget_periode > 0 else 0
            reste = budget_periode - dep

            it_cat = cellule_categorie(cat)
            it_cat.setData(cat, Qt.UserRole)

            it_bud = QStandardItem(fmt_euro(budget) if budget else "—")
            it_bud.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            it_dep = QStandardItem(fmt_euro(dep))
            it_dep.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            it_prog = QStandardItem("")
            it_prog.setData(ratio, Qt.UserRole)

            # Le reste porte son signe (choix de l'auteur du 08/10/2026).
            it_reste = QStandardItem(fmt_euro_signe(reste) if budget else "—")
            it_reste.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if budget:
                if reste < 0:
                    it_reste.setForeground(QBrush(QColor(T["debit"])))
                else:
                    it_reste.setForeground(QBrush(QColor(T["credit"])))

            self.model.appendRow([it_cat, it_bud, it_dep, it_prog, it_reste])

            # Jauge dans la cellule : barre fine, pourcentage à côté
            # (essai de design moderne, 11-12-2026).
            self.table.setIndexWidget(self.model.index(i, 3),
                                      JaugeBudget(ratio, budget_periode))
        # Tableau reconstruit : « Modifier » suit la sélection réelle.
        self.btn_edit.setEnabled(self.table.currentIndex().isValid())

    def _jauges_suivent_la_selection(self):
        """Chaque jauge sait si sa ligne est choisie (voir JaugeBudget.choisie)."""
        choisies = {i.row() for i in self.table.selectionModel().selectedRows()}
        for r in range(self.model.rowCount()):
            jauge = self.table.indexWidget(self.model.index(r, 3))
            if isinstance(jauge, JaugeBudget):
                jauge.choisie(r in choisies)

    def _ajouter_budget(self):
        """« Ajouter un budget… » : toujours demander la catégorie. Le
        tableau ne montre que les catégories qui ont un budget ou des
        dépenses sur la période ; sans ce choix, une base neuve ne pouvait
        recevoir aucun budget (audit du 23/09/2026)."""
        cat = self._choisir_categorie()
        if cat:
            self._demander_budget(cat)

    def _edit_budget(self):
        """« Modifier le budget… » ou double-clic : la ligne choisie. Sans
        ligne choisie, revient à « Ajouter un budget… »."""
        idx = self.table.currentIndex()
        cat = self.model.item(idx.row(), 0).data(Qt.UserRole) \
            if idx.isValid() else None
        if not cat:
            self._ajouter_budget()
            return
        self._demander_budget(cat)

    def _demander_budget(self, cat: str):
        """Demande le montant mensuel de `cat`, puis l'enregistre."""
        current = self.db.list_budgets().get(cat, 0)
        v, ok = demander_montant(
            self, "Budget mensuel",
            f"Budget mensuel pour « {cat} » (en €) :", current)
        if not ok:
            return
        self.db.set_budget(cat, v)
        self.refresh()
        self.budget_changed.emit()

    def _choisir_categorie(self) -> str:
        """Liste des catégories de dépense, pour en budgéter une qui n'est
        pas encore dans le tableau. Renvoie '' si l'on annule."""
        cats = [c for c in self.db.categories_proposees()
                if c not in ("Revenus", "Transaction exclue")]
        cat, ok = demander_choix(
            self, "Budget mensuel", "Pour quelle catégorie ?", cats, "Choisir")
        return cat if ok else ""
