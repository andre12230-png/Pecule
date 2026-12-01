"""Vue Règles auto."""

import uuid
from datetime import date
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import (
    QColor, QStandardItemModel, QStandardItem, QKeySequence, QShortcut, QBrush,
)
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableView, QAbstractItemView,
    QDialog, QMessageBox, QMenu,
)

from ...accords import accorde, pluriel
from ...theme import T
from ...utils import (
    fmt_date_fr, fmt_euro,
)
from ...database import Database
from ...rules import apply_rules_to_tx

from ..dialogs import CATEGORIE_MANQUANTE, MOTIF_TROP_COURT, RuleDialog
from ..models import EtatVide, cellule_categorie, colonnes_sans_coupure
from ..widgets import confirmer

class RulesView(QWidget):
    rules_changed = Signal()

    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        v = QVBoxLayout(self)
        v.setContentsMargins(8, 8, 8, 8)

        toolbar = QHBoxLayout()
        self.btn_new = QPushButton("➕ Nouvelle règle")
        self.btn_new.clicked.connect(self.new_rule)
        toolbar.addWidget(self.btn_new)
        # Tous les boutons au-dessus du tableau, comme dans le Prévisionnel :
        # les actions sur une règle à gauche, l'outil d'ensemble à droite
        # (relecture de design du 01/10/2026 : Modifier et Supprimer étaient
        # en bas).
        self.btn_edit = QPushButton("✏️ Modifier la règle")
        self.btn_edit.clicked.connect(self.edit_selected)
        toolbar.addWidget(self.btn_edit)
        self.btn_del = QPushButton("🗑 Supprimer la règle")
        self.btn_del.clicked.connect(self.delete_selected)
        toolbar.addWidget(self.btn_del)
        toolbar.addStretch()
        self.btn_apply = QPushButton("🔄 Appliquer aux opérations existantes")
        self.btn_apply.clicked.connect(self.apply_all)
        toolbar.addWidget(self.btn_apply)
        v.addLayout(toolbar)

        self.model = QStandardItemModel(0, 6, self)
        self.model.setHorizontalHeaderLabels(
            ["Motif", "Montant exact", "Sens", "Catégorie", "Sous-catégorie", "Créée le"])
        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self.edit_selected)
        # Une colonne de texte prend la place restante, les chiffres la
        # largeur de leur contenu : réglées toutes à la main, l'en-tête
        # s'arrêtait avant le bord (relecture de design du 01/10/2026).
        colonnes_sans_coupure(self.table, au_contenu=(1, 2, 5), etirable=0,
                              largeurs={3: 180, 4: 180})
        v.addWidget(self.table)
        self.etat_vide = EtatVide(
            self.table,
            "Aucune règle pour l'instant.\nUne règle classe d'elle-même les "
            "opérations dont le libellé contient un mot : « ➕ Nouvelle "
            "règle », ou cochez « Mémoriser » en modifiant une opération.")

        # Raccourci clavier Suppr (limité à cette vue) + menu contextuel (clic droit)
        sc_del = QShortcut(QKeySequence("Delete"), self.table, activated=self.delete_selected)
        sc_del.setContext(Qt.WidgetWithChildrenShortcut)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._show_context_menu)

    def _show_context_menu(self, pos):
        if not self._selected_id():
            return
        menu = QMenu(self)
        act_edit = menu.addAction("✏️ Modifier la règle")
        act_del = menu.addAction("🗑 Supprimer la règle")
        chosen = menu.exec(self.table.viewport().mapToGlobal(pos))
        if chosen == act_edit:
            self.edit_selected()
        elif chosen == act_del:
            self.delete_selected()

    SENS_LBL = {"": "Les deux", "debit": "− Débit", "credit": "+ Crédit", None: "Les deux"}

    def refresh(self):
        rules = [dict(r) for r in self.db.list_rules()]
        self.model.setRowCount(0)
        for r in rules:
            sens = r.get("sens") or ""
            it_sens = QStandardItem(self.SENS_LBL.get(sens, "Les deux"))
            if sens == "debit":
                it_sens.setForeground(QBrush(QColor(T["debit"])))
            elif sens == "credit":
                it_sens.setForeground(QBrush(QColor(T["credit"])))
            items = [
                QStandardItem(r["pattern"]),
                QStandardItem(fmt_euro(r["amount"]) if r["amount"] is not None else "—"),
                it_sens,
                cellule_categorie(r["categorie"]),   # pastille, comme ailleurs
                QStandardItem(r["sous_cat"]),
                QStandardItem(fmt_date_fr(r["created_at"] or "")),
            ]
            for it in items:
                it.setData(r["id"], Qt.UserRole)
            self.model.appendRow(items)

    def _selected_id(self) -> Optional[str]:
        idx = self.table.currentIndex()
        if not idx.isValid():
            return None
        return self.model.item(idx.row(), 0).data(Qt.UserRole)

    def new_rule(self):
        cats = self.db.categories_proposees()
        dlg = RuleDialog(self, None, cats)
        if dlg.exec() != QDialog.Accepted:
            return
        v = dlg.values()
        if len(v["pattern"]) < 2:
            QMessageBox.warning(self, "Motif trop court", MOTIF_TROP_COURT)
            return
        if not v["categorie"]:
            QMessageBox.warning(self, "Catégorie manquante", CATEGORIE_MANQUANTE)
            return
        v["id"] = str(uuid.uuid4())
        v["created_at"] = date.today().isoformat()
        self.db.insert_rule(v)
        self.refresh()
        self.rules_changed.emit()

    def edit_selected(self):
        rid = self._selected_id()
        if not rid:
            return
        row = next((dict(r) for r in self.db.list_rules() if r["id"] == rid), None)
        if not row:
            return
        cats = self.db.categories_proposees()
        dlg = RuleDialog(self, row, cats)
        if dlg.exec() != QDialog.Accepted:
            return
        v = dlg.values()
        if len(v["pattern"]) < 2:
            QMessageBox.warning(self, "Motif trop court", MOTIF_TROP_COURT)
            return
        if not v["categorie"]:
            QMessageBox.warning(self, "Catégorie manquante", CATEGORIE_MANQUANTE)
            return
        self.db.update_rule(rid, v)
        self.refresh()
        self.rules_changed.emit()

    def delete_selected(self):
        rid = self._selected_id()
        if not rid:
            return
        regle = next((dict(r) for r in self.db.list_rules() if r["id"] == rid), None)
        if not regle:
            return
        if not confirmer(
                self, "Supprimer la règle",
                f"Supprimer la règle « {regle['pattern']} » ?\n\n"
                "Les opérations déjà classées par elle gardent leur "
                "catégorie ; les prochaines ne seront plus classées "
                "automatiquement.",
                action="Supprimer la règle", garder="Garder", danger=True):
            return
        self.db.delete_rule(rid)
        self.refresh()
        self.rules_changed.emit()

    def apply_all(self):
        rules = [dict(r) for r in self.db.list_rules()]
        if not rules:
            QMessageBox.information(self, "Appliquer les règles", "Aucune règle à appliquer : créez-en une avec « ➕ Nouvelle règle ».")
            return
        txs = [dict(r) for r in self.db.list_tx()]
        modified = 0
        # Opérations déjà classées que les règles auraient changées : on les
        # laisse telles quelles (constat du 20/10/2026 : le bouton écrasait
        # les catégories corrigées à la main). Seules les « Non classé »
        # reçoivent la catégorie de la règle.
        gardees = 0
        # Opérations ventilées : laissées de côté, leurs parts ont été
        # réparties à la main entre plusieurs catégories.
        ventilees = self.db.ids_ventilees()
        n_ventilees = 0
        with self.db.batch():
            for tx in txs:
                ok, fields = apply_rules_to_tx(tx, rules)
                if tx["id"] in ventilees:
                    if ok and (fields.get("categorie") != tx.get("categorie")
                               or fields.get("sous_cat") != tx.get("sous_cat")):
                        n_ventilees += 1
                    continue
                if ok and (fields.get("categorie") != tx.get("categorie")
                           or fields.get("sous_cat") != tx.get("sous_cat")):
                    if tx.get("categorie") not in ("", "Non classé"):
                        gardees += 1
                        continue
                    self.db.update_tx(tx["id"], fields)
                    modified += 1
        msg = (f"{pluriel(modified, 'opération', 'opérations')} "
               f"{accorde(modified, 'classée', 'classées')}.")
        if gardees:
            msg += (f"\n\n{pluriel(gardees, 'opération', 'opérations')} "
                    f"{accorde(gardees, 'déjà classée a gardé', 'déjà classées ont gardé')} "
                    f"{accorde(gardees, 'sa', 'leur')} catégorie : le bouton ne remplace jamais un classement "
                    f"existant. Pour en changer une, modifiez-la dans Opérations.")
        if n_ventilees:
            msg += (f"\n\n{pluriel(n_ventilees, 'opération ventilée', 'opérations ventilées')} "
                    f"entre plusieurs catégories {accorde(n_ventilees, 'garde', 'gardent')} "
                    f"{accorde(n_ventilees, 'ses', 'leurs')} parts : les règles n'y "
                    "touchent pas.")
        QMessageBox.information(self, "Appliquer les règles", msg)
        self.rules_changed.emit()
