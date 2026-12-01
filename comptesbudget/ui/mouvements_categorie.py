"""Fenêtre « Mouvements d'une catégorie » (clic droit dans le Bilan).

Elle ne fait que montrer, en lecture seule, les opérations d'une catégorie
sur la période affichée : rien ne s'y modifie.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QDialog, QDialogButtonBox, QHeaderView, QLabel,
    QTableWidget, QTableWidgetItem, QVBoxLayout,
)

from ..theme import T
from ..utils import fmt_date_fr, fmt_euro_signe


class MouvementsCategorieDialog(QDialog):
    """lignes = liste de (date_iso, libellé, montant), déjà triée. Un
    quatrième élément facultatif (l'état d'une opération) ajoute une colonne
    « État » : elle sert au détail de l'encours de la carte.

    `principal` = (libellé, montant) remplace le total de toutes les lignes
    comme chiffre en gras ; `note` s'écrit alors en petit dessous (détail de
    la carte : le prochain prélèvement d'abord, le reste en petit)."""

    def __init__(self, categorie: str, periode: str, lignes: list,
                 parent=None, principal: tuple = None, note: str = ""):
        super().__init__(parent)
        self.setWindowTitle(f"Mouvements — {categorie}")
        self.resize(640, 460)
        v = QVBoxLayout(self)
        v.setSpacing(8)

        v.addWidget(QLabel(f"<b>{_esc(categorie)}</b> — {_esc(periode)}"))

        avec_etat = any(len(ligne) > 3 for ligne in lignes)
        entetes = ["Date", "Libellé", "Montant"] + (
            ["État"] if avec_etat else [])
        self.table = QTableWidget(len(lignes), len(entetes))
        self.table.setHorizontalHeaderLabels(entetes)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.verticalHeader().setVisible(False)
        entete = self.table.horizontalHeader()
        entete.setSectionResizeMode(1, QHeaderView.Stretch)
        if avec_etat:
            # « Annoncée par la banque » était coupé (essai du 19-11-2026).
            entete.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        for i, ligne in enumerate(lignes):
            jour, libelle, montant = ligne[:3]
            date_item = QTableWidgetItem(fmt_date_fr(jour))
            libelle_item = QTableWidgetItem(libelle)
            montant_item = QTableWidgetItem(fmt_euro_signe(montant))
            montant_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            montant_item.setForeground(
                self._couleur(T["debit"] if montant < 0 else T["credit"]))
            for col, item in enumerate((date_item, libelle_item,
                                        montant_item)):
                self.table.setItem(i, col, item)
            if avec_etat:
                self.table.setItem(i, 3, QTableWidgetItem(
                    ligne[3] if len(ligne) > 3 else ""))
        v.addWidget(self.table, 1)

        total = sum(ligne[2] for ligne in lignes)
        if principal:
            libelle_total, montant_total = principal
            self.total = QLabel(
                f"<b>{_esc(libelle_total)} : "
                f"{fmt_euro_signe(montant_total)}</b>")
        else:
            self.total = QLabel(
                f"<b>Total : {fmt_euro_signe(total)}</b> "
                f"({len(lignes)} opération{'s' if len(lignes) > 1 else ''})")
        self.total.setTextFormat(Qt.RichText)
        v.addWidget(self.total)
        # Ce qui pourrait prêter à confusion, en petit et en gris.
        self.note = QLabel(note)
        self.note.setWordWrap(True)
        self.note.setStyleSheet(
            f"color:{T['texte_secondaire']}; font-size:8pt")
        self.note.setVisible(bool(note))
        v.addWidget(self.note)

        boutons = QDialogButtonBox(QDialogButtonBox.Close)
        boutons.button(QDialogButtonBox.Close).setText("Fermer")
        boutons.rejected.connect(self.reject)
        v.addWidget(boutons)

    @staticmethod
    def _couleur(code: str):
        from PySide6.QtGui import QColor
        return QColor(code)


def _esc(texte: str) -> str:
    from html import escape
    return escape(texte)
