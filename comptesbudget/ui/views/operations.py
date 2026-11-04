"""Vue Opérations."""

import os
import sqlite3
import uuid
from datetime import date
from typing import Optional

from PySide6.QtCore import Qt, Signal, QStandardPaths, QUrl
from PySide6.QtGui import (
    QKeySequence, QShortcut, QDesktopServices,
)
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QComboBox, QTableView, QAbstractItemView,
    QDialog, QMenu, QMessageBox, QFileDialog, QFrame,
)

from ...constants import (
    FREQUENCIES, type_affiche,
)
from ...accords import accorde, pluriel
from ...destinations import avec_extension, destination_refusee
from ...theme import T
from ...utils import (
    deaccent, fmt_date_fr, fmt_euro, in_period,
)
from ...database import Database
from ...erreurs import erreur_en_clair
from ...export_csv import ecrire_csv_operations
from ...recurring import echeances_decouvertes
from ...recherche import correspond, mots_cherches, remplir_menu_champs
from ...rules import apply_rules_to_tx

from ..flow_layout import FlowLayout
from ..models import (
    EtatVide, TxTableModel, charger_en_conservant_le_tri,
    colonnes_des_operations,
)
from ..dialogs import (
    CategorieEnMasseDialog, TxDialog, VirementDialog, signaler_cote_protege,
)
from ..widgets import confirmer

class OperationsView(QWidget):
    tx_changed = Signal()  # émis quand une transaction est ajoutée/modifiée/supprimée

    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.transactions: list[dict] = []
        self.filtered: list[dict] = []
        self.period = "all"
        self.date_mode = "valeur"  # "operation" ou "valeur"

        v = QVBoxLayout(self)
        v.setContentsMargins(8, 8, 8, 8)

        # Barre d'outils. Les filtres sont rangés « en flux » : quand la
        # fenêtre est large ils tiennent sur une ligne comme avant, et quand
        # elle est étroite (moitié d'écran) ils passent sur deux lignes au lieu
        # d'imposer 1500 pixels de large à toute la fenêtre. Voir flow_layout.py.
        barre = QHBoxLayout()
        toolbar = FlowLayout(espacement=6)
        barre.addLayout(toolbar, 1)
        self.btn_new = QPushButton("➕ Nouvelle")
        self.btn_new.clicked.connect(self.add_tx)
        toolbar.addWidget(self.btn_new)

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

        self.search = QLineEdit()
        # Texte court, qui tient dans le champ ; le détail est dans
        # l'infobulle. L'ancien (« … date (12/05/2026)… ») était coupé à
        # 1280 px de large (audit du 14/10/2026, A10).
        self.search.setPlaceholderText("Libellé, montant (45,30), date…")
        self.search.setToolTip(
            "Cherche dans le libellé, le montant (45,30) ou la date "
            "(12/05/2026) des opérations affichées.\n"
            "Pour tout l'historique : Rechercher, dans le menu de gauche "
            "(Ctrl+F).")
        # Largeur constante : dans la disposition en flux, les éléments
        # gardent leur taille souhaitée, il faut donc la fixer ici (sinon le
        # champ se réduit et il ne reste que « Li… »).
        self.search.setFixedWidth(260)
        self.search.textChanged.connect(self.refresh)
        toolbar.addWidget(self.search)

        def ajouter_filtre(texte, controle):
            """Range une étiquette et sa liste déroulante dans un même bloc :
            la disposition en flux ne peut donc jamais les séparer quand elle
            passe à la ligne."""
            bloc = QWidget()
            ligne = QHBoxLayout(bloc)
            ligne.setContentsMargins(0, 0, 0, 0)
            ligne.setSpacing(6)
            ligne.addWidget(QLabel(texte))
            ligne.addWidget(controle)
            toolbar.addWidget(bloc)

        # Où chercher (04/11/2026) : « Tout » au départ, comme avant ; ou
        # le libellé seul, ou la note seule.
        self.champ_recherche = QComboBox()
        remplir_menu_champs(self.champ_recherche)
        self.champ_recherche.setToolTip(
            "Où chercher le texte tapé : partout (libellé, note, montant, "
            "date…), dans le libellé seulement, ou dans la note seulement.")
        self.champ_recherche.currentIndexChanged.connect(self.refresh)
        ajouter_filtre("Dans :", self.champ_recherche)

        self.cat_filter = QComboBox()
        self.cat_filter.currentTextChanged.connect(self.refresh)
        ajouter_filtre("Catégorie :", self.cat_filter)

        self.optype_filter = QComboBox()
        self.optype_filter.setMinimumWidth(140)
        self.optype_filter.currentTextChanged.connect(self.refresh)
        ajouter_filtre("Type :", self.optype_filter)

        self.type_filter = QComboBox()
        self.type_filter.addItems(["Tous", "Débit", "Crédit"])
        self.type_filter.currentTextChanged.connect(self.refresh)
        ajouter_filtre("Sens :", self.type_filter)

        self.pt_filter = QComboBox()
        self.pt_filter.addItems(
            ["Toutes", "Non pointées", "Pointées", "Échéances prévues"])
        self.pt_filter.currentTextChanged.connect(self.refresh)
        ajouter_filtre("Pointage :", self.pt_filter)

        # Compteur à droite, hors du flux des filtres : il reste collé au
        # bord droit, les filtres se replient sous lui si la place manque.
        self.lbl_count = QLabel("0 opération")
        self.lbl_count.setStyleSheet(f"color:{T['texte_discret']}")
        barre.addWidget(self.lbl_count, 0, Qt.AlignVCenter)

        v.addLayout(barre)

        # Bandeau « Annuler » après une suppression (28/09/2026). Il reste
        # affiché jusqu'à ce qu'on le ferme, qu'on supprime autre chose ou
        # qu'on change de compte : pas de minuterie qui le ferait disparaître
        # avant qu'on ait eu le temps de le lire.
        self._supprimees: list[dict] = []
        self._compte_suppression = None
        self.bandeau_annuler = QFrame()
        self.bandeau_annuler.setObjectName("bandeauAnnuler")
        self.bandeau_annuler.setStyleSheet(
            f"QFrame#bandeauAnnuler {{ background:{T['alerte_fond']}; "
            f"border:1px solid {T['alerte_cadre']}; border-radius:4px; }}"
            f"QLabel {{ color:{T['alerte_texte']}; }}")
        ligne_annuler = QHBoxLayout(self.bandeau_annuler)
        ligne_annuler.setContentsMargins(10, 4, 6, 4)
        self.lbl_annuler = QLabel()
        ligne_annuler.addWidget(self.lbl_annuler)
        self.btn_annuler = QPushButton("↩ Annuler la suppression")
        self.btn_annuler.clicked.connect(self.annuler_suppression)
        ligne_annuler.addWidget(self.btn_annuler)
        ligne_annuler.addStretch(1)
        fermer = QPushButton("✕")
        fermer.setFlat(True)
        fermer.setToolTip("Fermer ce bandeau (la suppression est gardée)")
        fermer.clicked.connect(self._oublier_suppression)
        ligne_annuler.addWidget(fermer)
        self.bandeau_annuler.setVisible(False)
        v.addWidget(self.bandeau_annuler)

        # Tableau
        self.model = TxTableModel()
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

        # Tri par clic sur les en-têtes. Départ sur la date qui correspond au
        # mode d'affichage, de la plus récente à la plus ancienne — l'ordre
        # habituel du relevé.
        self.table.setSortingEnabled(True)
        h.setSortIndicatorShown(True)
        self.table.sortByColumn(TxTableModel.COL_DATE_VALEUR, Qt.DescendingOrder)

        v.addWidget(self.table)
        self.etat_vide = EtatVide(self.table)   # texte posé à chaque refresh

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
        # Catégories disponibles
        cats = sorted(set(t.get("categorie") for t in self.transactions if t.get("categorie")))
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
        optypes = sorted(set((t.get("type") or "").strip()
                             for t in self.transactions
                             if (t.get("type") or "").strip()))
        # Accentué à l'écran (« Prélèvement »), brut dans la donnée de la
        # ligne (« Prelevement ») : c'est elle que le filtre compare.
        cur_opt = self.optype_filter.currentData()
        self.optype_filter.blockSignals(True)
        self.optype_filter.clear()
        self.optype_filter.addItem("Tous", "Tous")
        for typ in sorted(optypes, key=lambda x: deaccent(type_affiche(x))):
            self.optype_filter.addItem(type_affiche(typ), typ)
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
            if not toutes_periodes and not in_period(self._eff_date(t), self.period):
                return False
            if not correspond(t, words, champ):
                return False
            if cat and cat != "Toutes" and t.get("categorie") != cat:
                return False
            if opt and opt != "Tous" and (t.get("type") or "").strip() != opt:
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
                    "téléchargé chez votre banque (📥 Importer un relevé, à "
                    "gauche), ou saisissez une opération (➕ Nouvelle).")
        elif filtres:
            vide = ("Aucune opération ne correspond aux filtres choisis.\n"
                    "Remettez « Toutes » ou « Tous » dans les menus, ou "
                    "videz la recherche.")
        else:
            vide = ("Aucune opération sur cette période.\nChoisissez une "
                    "autre période en haut, ou « Toute la période ».")
        self.etat_vide.changer_texte(vide)

        solde = sum(t.get("montant", 0) for t in self.filtered)
        pointed = [t for t in self.filtered if t.get("pointee")]
        solde_p = sum(t.get("montant", 0) for t in pointed)
        # « Mouvement », comme la tuile du Bilan : la somme des lignes
        # affichées n'est pas un solde (relecture du 30/09/2026).
        mode_lbl = "date de valeur" if self.date_mode == "valeur" else "date d'opération"
        txt = (f"{pluriel(len(self.filtered), 'opération', 'opérations')} "
               f"— mouvement ({mode_lbl}) : {fmt_euro(solde)}")
        if toutes_periodes:
            # Sinon on croirait que le mois choisi contient toutes ces lignes.
            txt = "toute la période — " + txt
        if pointed:
            txt += f"   ✔ pointées : {fmt_euro(solde_p)}"
        self.lbl_count.setText(txt)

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
            t = par_id.get(item.data(Qt.UserRole)) if item is not None else None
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
            f"dans :\n{chemin}", parent=self)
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
            if item is not None and item.data(Qt.UserRole):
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
                t["pointee"] = 1 if pointee else 0
                if pointee:
                    t["prevue"] = 0
        self.refresh()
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
        menu.addAction(f"\u2714 Pointer {quoi}",
                       lambda: self.pointer_selection(True))
        menu.addAction(f"Dépointer {quoi}",
                       lambda: self.pointer_selection(False))
        menu.addSeparator()
        if n == 1:
            menu.addAction("\u270f Modifier", self.edit_selected)
        de_quoi = "de cette op\u00e9ration" if n == 1 else f"de ces {n} op\u00e9rations"
        menu.addAction(f"\U0001f3f7 Changer la cat\u00e9gorie {de_quoi}\u2026",
                       self.recategoriser_selection)
        menu.addAction(f"\U0001f5d1 Supprimer {quoi}", self.delete_selected)
        return menu

    def recategoriser_selection(self):
        """Clic droit \u00ab Changer la cat\u00e9gorie\u2026 \u00bb : une seule question pour
        toute la s\u00e9lection, au lieu d'ouvrir chaque op\u00e9ration."""
        ids = self.selected_tx_ids()
        if not ids:
            return
        choisies = [t for t in self.transactions if t["id"] in set(ids)]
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

    def appliquer_categorie(self, ids: list[str], categorie: str, sous_cat: str):
        """Range les op\u00e9rations d\u00e9sign\u00e9es dans la cat\u00e9gorie donn\u00e9e. Les r\u00e8gles
        auto ne sont pas touch\u00e9es : seules ces op\u00e9rations-l\u00e0 changent."""
        with self.db.batch():
            for tx_id in ids:
                self.db.update_tx(tx_id, {"categorie": categorie,
                                          "sous_cat": sous_cat})
        self.reload_from_db()
        self.tx_changed.emit()

    def handle_click(self, index):
        """Clic sur la colonne P → bascule le pointage."""
        if index.column() != 0:
            return
        tx_id = self.model.item(index.row(), 0).data(Qt.UserRole)
        if not tx_id:
            return
        self.db.toggle_pointee(tx_id)
        # Mise à jour locale
        for t in self.transactions:
            if t["id"] == tx_id:
                t["pointee"] = 0 if t.get("pointee") else 1
                break
        self.refresh()
        self.tx_changed.emit()

    def _maybe_create_recurring(self, v: dict, tx_data: dict):
        """Crée une opération récurrente si la case correspondante a été cochée."""
        if not v.get("_create_recurring"):
            return
        r = v.get("_recurring") or {}
        rec = {
            "id":           str(uuid.uuid4()),
            "libelle":      tx_data.get("libelle", ""),
            "montant":      tx_data.get("montant", 0),
            "categorie":    tx_data.get("categorie", "Non classé"),
            "sous_cat":     tx_data.get("sous_cat", ""),
            "type":         tx_data.get("type", ""),
            "frequency":    r.get("frequency", "monthly"),
            "day_of_month": r.get("day_of_month", 1),
            "start_date":   r.get("start_date") or tx_data.get("date"),
            "end_date":     r.get("end_date"),
            "actif":        r.get("actif", 1),
        }
        self.db.insert_recurring(rec)
        freq_lbl = dict(FREQUENCIES).get(rec["frequency"], rec["frequency"])
        QMessageBox.information(self, "Opération récurrente",
            f"Récurrence créée : « {rec['libelle']} » — {freq_lbl}.\n"
            f"Visible dans l'onglet 🔮 Prévisionnel.")

    def _maybe_create_rule(self, v: dict):
        """Crée une règle si la case « Mémoriser » a été cochée."""
        if not v.get("_create_rule"):
            return
        r = v.get("_rule") or {}
        pattern = (r.get("pattern") or "").strip()
        if len(pattern) < 2:
            QMessageBox.warning(self, "Motif trop court",
                "La règle n'a pas été créée : son motif doit faire au moins "
                "2 caractères. L'opération, elle, est bien enregistrée.")
            return
        # La case Catégorie de la saisie s'ouvre vide depuis le 01/10/2026 :
        # une règle qui classerait en « Non classé » ne servirait à rien.
        if v.get("categorie", "") in ("", "Non classé"):
            QMessageBox.warning(self, "Catégorie manquante",
                "La règle n'a pas été créée : choisissez la catégorie qu'elle "
                "doit donner. L'opération, elle, est bien enregistrée.")
            return
        # Si une règle au même motif (et même filtre montant) existe : on met à jour
        amt = r.get("amount")
        existing = None
        for rr in self.db.list_rules():
            if (rr["pattern"].lower() == pattern.lower()
                    and ((rr["amount"] is None and amt is None)
                         or (rr["amount"] is not None and amt is not None
                             and abs(rr["amount"] - amt) < 0.005))):
                existing = dict(rr); break
        # La règle hérite du sens de l'opération d'origine : une dépense crée
        # une règle « débit seulement » (un futur remboursement du même
        # commerçant ne sera donc pas reclassé en dépense), et inversement.
        m = v.get("montant")
        rule_data = {
            "pattern":      pattern,
            "amount":       amt,
            "sens":         "" if m is None else ("credit" if m > 0 else "debit"),
            "categorie":    v.get("categorie", ""),
            "sous_cat":     v.get("sous_cat", ""),
            "no_overwrite": r.get("no_overwrite", 0),
        }
        if existing:
            self.db.update_rule(existing["id"], rule_data)
            QMessageBox.information(self, "Règle mise à jour",
                f"La règle « {pattern} » classe désormais en « {v.get('categorie')} ».")
        else:
            rule_data["id"] = str(uuid.uuid4())
            rule_data["created_at"] = date.today().isoformat()
            self.db.insert_rule(rule_data)
            QMessageBox.information(self, "Règle créée",
                f"Nouvelle règle : les libellés qui contiennent « {pattern} » "
                f"seront classés en « {v.get('categorie')} ».")
        # Appliquer SEULEMENT cette règle aux opérations de l'historique qui
        # lui correspondent (avant : toutes les règles étaient rejouées sur
        # toute la base, ce qui pouvait défaire des catégories corrigées à la
        # main sans rapport avec la règle qu'on vient de créer).
        cible = [dict(r) for r in self.db.list_rules()
                 if r["pattern"].lower() == pattern.lower()]
        txs = [dict(r) for r in self.db.list_tx()]
        a_changer = []
        for tx in txs:
            ok, fields = apply_rules_to_tx(tx, cible)
            if ok and (fields.get("categorie") != tx.get("categorie")
                       or fields.get("sous_cat") != tx.get("sous_cat")):
                a_changer.append((tx, fields))
        if not a_changer:
            return

        # Rien n'est modifié sans accord : ces changements ne sont pas annulables.
        deja_classees = sorted({t.get("categorie") for t, _f in a_changer
                                if t.get("categorie") not in ("", "Non classé")})
        n = len(a_changer)
        msg = (f"{pluriel(n, 'opération', 'opérations')} de l'historique "
               f"{accorde(n, 'correspond', 'correspondent')} à "
               f"cette règle et {accorde(n, 'passerait', 'passeraient')} "
               f"en « {v.get('categorie')} ».")
        if deja_classees:
            msg += ("\n\n⚠ Dont des opérations déjà classées : "
                    + ", ".join(f"« {c} »" for c in deja_classees[:6])
                    + ("…" if len(deja_classees) > 6 else "")
                    + "\nLeur catégorie actuelle sera remplacée.")
        msg += "\n\nAppliquer la règle à l'historique ?"
        if not confirmer(self, "Appliquer la règle", msg,
                         action="Appliquer la règle", garder="Ne pas appliquer"):
            return

        with self.db.batch():
            for tx, fields in a_changer:
                self.db.update_tx(tx["id"], fields)
        n = len(a_changer)
        self.lbl_count.setText(
            f"{pluriel(n, 'opération', 'opérations')} "
            f"{accorde(n, 'recatégorisée', 'recatégorisées')} par la règle.")

    def add_tx(self):
        """Saisie d'une opération. Le bouton « Enregistrer et nouvelle » de la
        fenêtre relance le tour de boucle : on rouvre une fenêtre vide, avec
        la liste des catégories reconstruite (celle qu'on vient de créer y
        figure) et le tableau déjà rafraîchi."""
        while True:
            if not self._add_tx_une_fois():
                return

    def _add_tx_une_fois(self) -> bool:
        """Un seul passage. Renvoie True s'il faut enchaîner une saisie."""
        cats = self.db.categories_proposees()
        dlg = TxDialog(self, None, cats, self.transactions)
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
        return bool(getattr(dlg, "enchainer", False))

    def _suites_de_saisie(self, v: dict, v_db: dict):
        """Règle et récurrence demandées dans la fenêtre, une fois
        l'opération enregistrée. Si l'une échoue, on le dit : l'opération est
        enregistrée, mais ce n'est pas un succès complet (audit T05)."""
        suites = (
            ("Règle non créée", "la règle de catégorisation",
             lambda: self._maybe_create_rule(
                 {"_create_rule": v.get("_create_rule"),
                  "_rule": v.get("_rule"),
                  "categorie": v_db.get("categorie"),
                  "sous_cat": v_db.get("sous_cat"),
                  "montant": v_db.get("montant")})),
            ("Récurrence non créée", "l'opération récurrente",
             lambda: self._maybe_create_recurring(
                 {"_create_recurring": v.get("_create_recurring"),
                  "_recurring": v.get("_recurring")}, v_db)),
        )
        for titre, quoi, creer in suites:
            try:
                creer()
            except (sqlite3.Error, OSError) as e:
                QMessageBox.warning(
                    self, titre,
                    f"L'opération est bien enregistrée, mais {quoi} n'a pas "
                    f"pu être créée.\n\n{erreur_en_clair(e)}\n\nVous pouvez "
                    "la créer de nouveau en modifiant l'opération.")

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

    def edit_selected(self):
        tx_id = self.selected_tx_id()
        if not tx_id:
            return
        tx = next((t for t in self.transactions if t["id"] == tx_id), None)
        if not tx:
            return
        cats = self.db.categories_proposees()
        dlg = TxDialog(self, tx, cats, self.transactions)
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
        par_id = {t["id"]: dict(t) for t in self.transactions}
        copies = [par_id[i] for i in ids if i in par_id]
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
