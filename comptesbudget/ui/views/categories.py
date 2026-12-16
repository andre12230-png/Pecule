"""Vue Catégories (drill-down)."""

from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import (
    QColor, QStandardItemModel, QStandardItem, QBrush,
)
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTableView, QAbstractItemView,
    QDialog, QFrame, QSplitter,
)

from ...accords import pluriel
from ...theme import T
from ...utils import (
    carte_a_debit_differe, deaccent, fmt_euro, fmt_euro_signe, in_period,
    period_label,
)
from ...database import Database

from ..models import (
    SORT_ROLE, TEXTE_AUCUNE_OPERATION, EtatVide, TxTableModel, cellule_categorie, charger_en_conservant_le_tri,
    colonnes_des_operations, colonnes_sans_coupure,
)
from ..dialogs import (
    CategoriesMasqueesDialog, TxDialog, signaler_cote_protege,
    signaler_parts_ajustees,
)
from ..suites_saisie import appliquer_suites

# Tableau vide alors que le compte a des opérations hors de la période.
TEXTE_PERIODE_VIDE = ("Aucune opération sur cette période.\nChoisissez "
                      "une autre période avec les flèches ‹ › en haut.")
from ..widgets import confirmer, demander_choix


def _carte(nom: str) -> QFrame:
    """Carte blanche aux coins arrondis, sur le fond gris pâle de la page
    (essai de design moderne, 11-12-2026, comme le Bilan et le Budget)."""
    carte = QFrame()
    carte.setObjectName(nom)
    carte.setStyleSheet(
        f"QFrame#{nom} {{ background: {T['moderne_carte']}; "
        f"border: 1px solid {T['moderne_bord']}; border-radius: 12px; }}")
    return carte


def _tableau_moderne(table: QTableView) -> None:
    """Tableau posé dans une carte : sans quadrillage ni cadre, une ligne sur
    deux grisée, en-têtes gris sans relief soulignés d'un trait fin."""
    table.setShowGrid(False)
    table.setFrameShape(QFrame.NoFrame)
    table.setAlternatingRowColors(True)
    table.setStyleSheet(
        f"QTableView {{ background: {T['moderne_carte']}; "
        f"alternate-background-color: {T['moderne_fond']}; border: none; }}"
        f"QHeaderView::section {{ background: {T['moderne_carte']}; "
        f"color: {T['moderne_discret']}; border: none; "
        f"border-bottom: 1px solid {T['moderne_bord']}; padding: 5px 2px; }}")


def _style_titre() -> str:
    """Titre posé sur une carte (comme le Bilan). Une fonction et non une
    constante : les couleurs se lisent à la création de l'écran, après le
    choix du thème clair ou sombre."""
    return (f"background: transparent; color: {T['moderne_titre']}; "
            "font-weight: 600; font-size: 11pt;")


def _style_discret() -> str:
    """Texte gris discret : aides, résumé, note du bas."""
    return f"background: transparent; color: {T['moderne_discret']};"


class CategoriesView(QWidget):
    cat_changed = Signal()

    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.period = "all"
        self.date_mode = "valeur"   # suit le sélecteur « Date » de la barre du haut
        self.current_cat: Optional[str] = None

        v = QVBoxLayout(self)
        # Essai de design moderne (11-12-2026) : fond gris pâle, chaque
        # tableau posé dans une carte blanche, comme le Bilan et le Budget.
        self.setObjectName("categoriesModerne")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(
            f"QWidget#categoriesModerne {{ background: {T['moderne_fond']}; }}")
        v.setContentsMargins(12, 10, 12, 10)
        v.setSpacing(8)

        splitter = QSplitter(Qt.Horizontal)
        # La poignée qui partage les deux cartes reste invisible : on voit
        # le fond gris entre elles, et l'on peut toujours la tirer.
        splitter.setHandleWidth(12)
        splitter.setStyleSheet("QSplitter::handle { background: transparent; }")

        # Panneau gauche : liste des catégories
        left = QWidget(); lv = QVBoxLayout(left); lv.setContentsMargins(0, 0, 0, 0)
        self.cats_model = QStandardItemModel(0, 3, self)
        self.cats_model.setHorizontalHeaderLabels(["Catégorie", "Nb", "Total"])
        self.cats_table = QTableView()
        self.cats_table.setModel(self.cats_model)
        self.cats_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.cats_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.cats_table.verticalHeader().setVisible(False)
        self.cats_table.clicked.connect(self._on_cat_clicked)
        # Tri par clic : par nom, par nombre d'opérations ou par total
        self.cats_model.setSortRole(SORT_ROLE)
        # Tri de départ de A à Z. L'indicateur de Qt est décroissant par
        # défaut : le tableau s'ouvrait de Z à A (relecture de design du
        # 01/10/2026). Un tri choisi ensuite d'un clic sur l'en-tête est gardé.
        self.cats_table.horizontalHeader().setSortIndicator(0, Qt.AscendingOrder)
        self.cats_table.setSortingEnabled(True)
        self.cats_table.horizontalHeader().setSortIndicatorShown(True)
        # Nb et Total à la largeur de leur contenu, le nom prend le reste :
        # à 1280 px, le total était coupé (« -16 » pour -161,75 €).
        colonnes_sans_coupure(self.cats_table, au_contenu=(1, 2), etirable=0)
        _tableau_moderne(self.cats_table)
        # Lignes un peu plus hautes : la liste respire.
        self.cats_table.verticalHeader().setDefaultSectionSize(34)
        self.carte_categories = _carte("carteCategories")
        dans_gauche = QVBoxLayout(self.carte_categories)
        # Un pixel sur les côtés : le trait de la carte reste visible ; en
        # bas, un peu plus, pour que l'arrondi ne soit pas mangé.
        dans_gauche.setContentsMargins(1, 4, 1, 10)
        dans_gauche.setSpacing(0)
        # Titre écrit sur la carte, et en dessous, en gris, ce qu'on y fait
        # (avant : une seule ligne « Catégories — cliquez pour voir… »).
        self.titre_categories = QLabel("Catégories")
        self.titre_categories.setStyleSheet(_style_titre() + "padding: 8px 12px 0px 12px;")
        self.aide_categories = QLabel(
            "Cliquez sur une catégorie pour voir ses opérations.")
        self.aide_categories.setWordWrap(True)
        self.aide_categories.setStyleSheet(_style_discret() + "padding: 2px 12px 8px 12px;")
        dans_gauche.addWidget(self.titre_categories)
        dans_gauche.addWidget(self.aide_categories)
        dans_gauche.addWidget(self.cats_table, 1)
        lv.addWidget(self.carte_categories, 1)
        # Pourquoi, et quoi faire (audit du 08/10/2026) : texte posé à
        # chaque refresh, selon que le compte est vide ou la période seule.
        self.etat_vide_cats = EtatVide(self.cats_table, TEXTE_PERIODE_VIDE)
        # Les 17 catégories livrées d'origine sont proposées même si l'on
        # ne s'en sert jamais. Ce bouton permet d'écarter celles qui ne
        # servent pas — sans rien supprimer.
        self.btn_masquer = QPushButton("👁️ Catégories proposées…")
        self.btn_masquer.setToolTip(
            "Retirer des listes déroulantes les catégories que vous "
            "n'utilisez pas. Rien n'est supprimé.")
        self.btn_masquer.clicked.connect(self._choisir_categories_proposees)
        # En bas de la carte, sous la liste qu'il règle.
        pied = QHBoxLayout()
        pied.setContentsMargins(10, 8, 10, 0)
        pied.addWidget(self.btn_masquer)
        pied.addStretch()
        dans_gauche.addLayout(pied)
        splitter.addWidget(left)

        # Panneau droit : transactions de la catégorie sélectionnée
        right = QWidget(); rv = QVBoxLayout(right); rv.setContentsMargins(0, 0, 0, 0)
        # En-tête de la carte : le nom de la catégorie en titre, en dessous
        # en gris le nombre d'opérations et leur total ; le bouton à droite.
        self.cat_title = QLabel("Sélectionnez une catégorie")
        self.cat_title.setStyleSheet(_style_titre())
        self.cat_resume = QLabel("")
        self.cat_resume.setStyleSheet(_style_discret())
        noms = QVBoxLayout()
        noms.setSpacing(2)
        noms.addWidget(self.cat_title)
        noms.addWidget(self.cat_resume)
        action_row = QHBoxLayout()
        action_row.setContentsMargins(12, 8, 10, 8)
        action_row.addLayout(noms, 1)
        self.btn_recat = QPushButton("🏷️ Recatégoriser toutes ces opérations…")
        self.btn_recat.clicked.connect(self._recategorize)
        self.btn_recat.setEnabled(False)
        action_row.addWidget(self.btn_recat, 0, Qt.AlignVCenter)

        self.tx_model = TxTableModel()
        self.tx_table = QTableView()
        self.tx_table.setModel(self.tx_model)
        self.tx_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tx_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tx_table.verticalHeader().setVisible(False)
        self.tx_table.doubleClicked.connect(self._edit_tx)
        # Mêmes largeurs que la vue Opérations, dans un panneau plus étroit :
        # la colonne « Catégorie » redisait sur chaque ligne le nom écrit en
        # titre, elle est masquée. Sous-catégorie et Type prennent la largeur
        # de leur contenu (colonnes_des_operations) : Débit et Crédit, qui
        # sortaient du panneau à 1280 px, y tiennent.
        colonnes_des_operations(self.tx_table)
        self.tx_table.setColumnHidden(4, True)
        # « Date opér. » masquée aussi (demande de l'auteur du 16-12-2026) :
        # le tableau ne garde que la date de valeur, sur laquelle il est trié.
        self.tx_table.setColumnHidden(TxTableModel.COL_DATE_OP, True)
        self.tx_table.setSortingEnabled(True)
        self.tx_table.horizontalHeader().setSortIndicatorShown(True)
        self.tx_table.sortByColumn(TxTableModel.COL_DATE_VALEUR, Qt.DescendingOrder)
        _tableau_moderne(self.tx_table)
        self.carte_operations = _carte("carteOperationsCategorie")
        dans_droite = QVBoxLayout(self.carte_operations)
        dans_droite.setContentsMargins(1, 4, 1, 10)
        dans_droite.setSpacing(0)
        dans_droite.addLayout(action_row)
        dans_droite.addWidget(self.tx_table, 1)
        rv.addWidget(self.carte_operations, 1)
        self.etat_vide_ops = EtatVide(
            self.tx_table,
            "Cliquez sur une catégorie, à gauche, pour voir ses opérations.")

        splitter.addWidget(right)
        # 300 px : « Restaurants & Sorties » y tient (à 280, il se coupait,
        # vu le 11-12-2026), et le libellé des opérations garde presque sa
        # largeur d'avant les cartes. La place d'une fenêtre agrandie va au
        # libellé, qui se coupe le premier.
        splitter.setSizes([300, 720])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        # Facteur 1 : toute la hauteur libre va aux tableaux. Sans lui, la
        # note du bas en prenait la moitié et laissait un grand vide sous
        # des tableaux arrêtés à mi-hauteur (audit de design du 04/10/2026).
        v.addWidget(splitter, 1)

        # À quelle date ces totaux sont comptés. Sans cette ligne, l'onglet
        # affiche 248,93 € en Shopping là où le Budget affiche 0,00 € pour le
        # même mois, sans que rien n'explique l'écart : ici on suit le
        # sélecteur « Date », le Budget compte toujours à la date d'achat.
        self.info_date = QLabel("")
        self.info_date.setWordWrap(True)
        self.info_date.setStyleSheet(
            _style_discret() + "font-size: 9pt; padding: 0px 4px;")
        v.addWidget(self.info_date)

    def _eff_date(self, t: dict) -> str:
        """Date utilisée pour la période affichée : elle suit le sélecteur
        « Date » de la barre du haut, comme le Bilan et les Opérations."""
        if self.date_mode == "valeur":
            return t.get("date_valeur") or t.get("date", "")
        return t.get("date", "")

    def _maj_info_date(self, toutes: list[dict]):
        """Dit à quelle date les totaux sont comptés, et prévient quand cela
        les éloigne de l'onglet Budget.

        L'avertissement ne s'affiche que s'il peut arriver : il faut à la fois
        compter en date de valeur et une carte à débit différé — sur une carte
        à débit immédiat, les deux dates se confondent et il n'y a rien à
        signaler."""
        if self.date_mode != "valeur":
            self.info_date.setText(
                "Totaux comptés à la <b>date d'opération</b> — le jour de "
                "l'achat, comme l'écran Budget.")
            return
        texte = ("Totaux comptés à la <b>date de valeur</b> — le jour où la "
                 "banque débite.")
        if carte_a_debit_differe(toutes):
            texte += (" Vos achats par carte comptent donc dans le mois du "
                      "prélèvement, pas dans celui de l'achat : l'écran "
                      "Budget, lui, compte toujours à la date d'achat, et ses "
                      "totaux diffèrent d'autant. Le sélecteur « Date » en "
                      "haut de l'écran change ce choix.")
        self.info_date.setText(texte)

    def refresh(self):
        # Ventilations dépliées : un ticket ventilé apparaît dans chacune de
        # ses catégories, pour le montant de sa part.
        toutes = self.db.list_tx_deplie()
        self._maj_info_date(toutes)
        # Compte sans aucune opération : importer, pas changer de période
        # (analyse du 16/10/2026).
        self.etat_vide_cats.changer_texte(
            TEXTE_AUCUNE_OPERATION if not toutes else TEXTE_PERIODE_VIDE)
        txs = [t for t in toutes if in_period(self._eff_date(t), self.period)]
        by_cat = {}
        for t in txs:
            c = t.get("categorie", "Non classé")
            by_cat.setdefault(c, []).append(t)

        self.cats_table.setSortingEnabled(False)   # rétabli après remplissage
        self.cats_model.setRowCount(0)
        for c in sorted(by_cat.keys()):
            n = len(by_cat[c])
            tot = sum(t["montant"] for t in by_cat[c])
            it_c = cellule_categorie(c)
            it_c.setData(c, Qt.UserRole)
            it_c.setData(deaccent(c), SORT_ROLE)
            it_n = QStandardItem(str(n)); it_n.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            it_n.setData(n, SORT_ROLE)          # trier sur le nombre, pas « 10 » < « 9 »
            it_t = QStandardItem(fmt_euro_signe(tot)); it_t.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            it_t.setForeground(QBrush(QColor(T["debit"] if tot < 0 else T["credit"])))
            it_t.setData(tot, SORT_ROLE)
            self.cats_model.appendRow([it_c, it_n, it_t])
        self.cats_table.setSortingEnabled(True)

        # Re-rendu du panneau de droite avec la catégorie actuelle
        if self.current_cat and self.current_cat in by_cat:
            self._show_cat(self.current_cat, by_cat[self.current_cat])
        else:
            self.current_cat = None
            self.tx_model.setRowCount(0)
            self.cat_title.setText("Sélectionnez une catégorie")
            self.cat_resume.setText("")
            self.btn_recat.setEnabled(False)

    def _choisir_categories_proposees(self):
        """Ouvre la fenêtre de choix, puis enregistre et rafraîchit."""
        dlg = CategoriesMasqueesDialog(self, self.db)
        if dlg.exec():
            self.db.set_categories_masquees(dlg.masquees())
            self.refresh()

    def _on_cat_clicked(self, index):
        cat = self.cats_model.item(index.row(), 0).data(Qt.UserRole)
        if not cat:
            return
        self.current_cat = cat
        txs = [t for t in self.db.list_tx_deplie()
               if t.get("categorie") == cat
               and in_period(self._eff_date(t), self.period)]
        self._show_cat(cat, txs)

    def _show_cat(self, cat: str, txs: list[dict]):
        txs = sorted(txs, key=self._eff_date, reverse=True)
        charger_en_conservant_le_tri(self.tx_table, self.tx_model, txs)
        total = sum(t["montant"] for t in txs)
        self.cat_title.setText(cat)
        self.cat_resume.setText(
            f"{pluriel(len(txs), 'opération', 'opérations')}  ·  "
            f"total {fmt_euro(total)}")
        self.btn_recat.setEnabled(True)

    def _edit_tx(self, index):
        if not index.isValid():
            return
        tx_id = self.tx_model.item(index.row(), 0).data(Qt.UserRole)
        if not tx_id:
            return
        row = next((dict(r) for r in self.db.list_tx() if r["id"] == tx_id), None)
        if not row:
            return
        # Parts d'une opération ventilée avant la modification : si le
        # montant change, on dira comment elles ont suivi.
        parts_avant = self.db.parts_de(tx_id)
        cats = self.db.categories_proposees()
        all_tx = [dict(r) for r in self.db.list_tx()]
        dlg = TxDialog(self, row, cats, all_tx)
        etat = {}

        def enregistrer(v):
            # Avant la fermeture de la fenêtre (audit du 04-11-2026, T05) :
            # si l'écriture échoue, la saisie reste à l'écran.
            v_db = {k: v[k] for k in v if not k.startswith("_")}
            etat.update(lien=self.db.modifier_avec_liee(tx_id, v_db),
                        v=v, v_db=v_db)

        dlg.enregistreur = enregistrer
        if dlg.exec() != QDialog.Accepted or not etat:
            return
        signaler_cote_protege(self, etat["lien"])
        signaler_parts_ajustees(self, parts_avant, self.db.parts_de(tx_id))
        # « Mémoriser » et « Opération récurrente » : comme depuis
        # Opérations (audit U01 ; avant, ignorées ici sans un mot).
        appliquer_suites(self, self.db, etat["v"], etat["v_db"])
        self.refresh()
        self.cat_changed.emit()

    def _recategorize(self):
        if not self.current_cat:
            return
        cats = self.db.categories_proposees()
        new_cat, ok = demander_choix(
            self, "Recatégoriser",
            f"Déplacer toutes les opérations de « {self.current_cat} » vers :",
            cats, "Continuer", modifiable=True)
        if not ok or not new_cat.strip() or new_cat == self.current_cat:
            return
        # Le bouton agit sur ce que l'écran montre : la catégorie POUR LA
        # PÉRIODE affichée. Auparavant il déplaçait toute la base, y compris
        # des opérations invisibles à l'écran.
        # Liste dépliée : les parts rangées dans cette catégorie déménagent
        # aussi (sinon une part resterait seule sous l'ancien nom).
        affected = [t for t in self.db.list_tx_deplie()
                    if t["categorie"] == self.current_cat
                    and in_period(self._eff_date(t), self.period)]
        if not affected:
            return
        portee = ("sur toute la période" if self.period == "all"
                  else f"sur la période affichée ({period_label(self.period)})")
        if not confirmer(
                self, "Recatégoriser",
                f"Déplacer {pluriel(len(affected), 'opération', 'opérations')} de « {self.current_cat} » "
                f"vers « {new_cat} » ?\n\n"
                f"Seules les opérations {portee} sont concernées.",
                action="Déplacer"):
            return
        with self.db.batch():
            for t in affected:
                self.db.changer_classement(t, {"categorie": new_cat.strip()})
        self.current_cat = new_cat.strip()
        self.refresh()
        self.cat_changed.emit()
