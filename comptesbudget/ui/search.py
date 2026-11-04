"""Recherche globale (Ctrl+F)."""


from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTableView, QAbstractItemView,
    QDialog, QComboBox,
)

from ..accords import accorde, pluriel
from ..theme import T
from ..utils import fmt_euro
from ..database import Database
from ..recherche import (
    CHAMPS, critere_recherche, mots_cherches, remplir_menu_champs,
    texte_cherche,
)

from .models import (
    TxTableModel, charger_en_conservant_le_tri, colonnes_des_operations,
)
from .dialogs import TxDialog, signaler_cote_protege
from .impression import FenetreApercu, html_operations
from .suites_saisie import appliquer_suites

class GlobalSearchDialog(QDialog):
    """Recherche dans TOUT l'historique, sans tenir compte de la période
    affichée : libellé, note, référence, catégorie, sous-catégorie, type,
    date (jj/mm/aaaa) et montant (virgule ou point). Plusieurs mots = tous
    requis. Double-clic sur un résultat pour modifier l'opération."""

    def __init__(self, parent, db: Database):
        super().__init__(parent)
        self.db = db
        self.changed = False
        self.setWindowTitle("🔎 Recherche globale")
        self.resize(1000, 580)

        v = QVBoxLayout(self)
        row = QHBoxLayout()
        row.addWidget(QLabel("🔎"))
        self.edit = QLineEdit()
        self.edit.setPlaceholderText(
            "Libellé, note, catégorie, montant (par exemple 45,30), date (12/05/2026)… "
            "— plusieurs mots : tous doivent correspondre")
        self.edit.textChanged.connect(self._search)
        row.addWidget(self.edit, 1)
        # Où chercher (04/11/2026) : « Tout » au départ, comme avant.
        row.addWidget(QLabel("Dans :"))
        self.champ_recherche = QComboBox()
        remplir_menu_champs(self.champ_recherche)
        self.champ_recherche.setToolTip(
            "Où chercher le texte tapé : partout (libellé, note, catégorie, "
            "montant, date…), dans le libellé seulement, ou dans la note "
            "seulement.")
        self.champ_recherche.currentIndexChanged.connect(self._search)
        row.addWidget(self.champ_recherche)
        v.addLayout(row)

        self.model = TxTableModel()
        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self._edit_tx)
        # Mêmes largeurs que la vue Opérations : dates et montants entiers.
        colonnes_des_operations(self.table)
        # Tri par clic sur les en-têtes, du plus récent au plus ancien au départ
        self.table.setSortingEnabled(True)
        self.table.horizontalHeader().setSortIndicatorShown(True)
        self.table.sortByColumn(TxTableModel.COL_DATE_OP, Qt.DescendingOrder)
        v.addWidget(self.table, 1)

        foot = QHBoxLayout()
        self.lbl = QLabel("")
        self.lbl.setStyleSheet(f"color:{T['texte_discret']}")
        foot.addWidget(self.lbl)
        foot.addStretch()
        # Imprimer le résultat (04/11/2026) : même aperçu que l'onglet
        # Opérations, avec « Imprimer… » et « Enregistrer en PDF… ».
        self.b_imprimer = QPushButton("🖨 Imprimer…")
        self.b_imprimer.setAutoDefault(False)
        self.b_imprimer.setDefault(False)
        self.b_imprimer.clicked.connect(self._imprimer)
        foot.addWidget(self.b_imprimer)
        b_close = QPushButton("Fermer")
        # Entrée dans le champ de recherche NE doit PAS fermer la fenêtre
        # (par défaut, Entrée « clique » le premier bouton du dialogue).
        b_close.setAutoDefault(False)
        b_close.setDefault(False)
        b_close.clicked.connect(self.accept)
        foot.addWidget(b_close)
        v.addLayout(foot)
        self.edit.returnPressed.connect(self._search)   # Entrée = relancer

        self._reindex()
        self._search()
        self.edit.setFocus()

    def _reindex(self):
        self._rows = [dict(r) for r in self.db.list_tx()]
        # Le texte où chercher est préparé une fois par champ, pas à chaque
        # lettre tapée : l'historique peut compter des milliers d'opérations.
        self._textes = {
            cle: [(t, texte_cherche(t, cle, globale=True)) for t in self._rows]
            for cle, _, _ in CHAMPS}

    def _search(self, *_):
        # Règles communes aux deux recherches : module recherche.
        words = mots_cherches(self.edit.text())
        champ = self.champ_recherche.currentData() or "tout"
        if words:
            res = [t for t, texte in self._textes[champ]
                   if all(w in texte for w in words)]
        else:
            res = list(self._rows)
        res.sort(key=lambda t: t.get("date", ""), reverse=True)
        self._resultats = res
        shown = res[:500]
        charger_en_conservant_le_tri(self.table, self.model, shown)
        total = sum(t.get("montant", 0) for t in res)
        if words:
            extra = " — affichage des 500 premières" if len(res) > 500 else ""
            n = len(res)
            self.lbl.setText(
                f"{pluriel(n, 'opération', 'opérations')} "
                f"{accorde(n, 'trouvée', 'trouvées')} — total {fmt_euro(total)}{extra}")
        else:
            self.lbl.setText(
                f"{len(self._rows)} opérations dans l'historique — tapez pour filtrer")

    def _edit_tx(self, index):
        if not index.isValid():
            return
        tx_id = self.model.item(index.row(), 0).data(Qt.UserRole)
        if not tx_id:
            return
        row = next((dict(r) for r in self.db.list_tx() if r["id"] == tx_id), None)
        if not row:
            return
        cats = self.db.categories_proposees()
        all_tx = [dict(r) for r in self.db.list_tx()]
        dlg = TxDialog(self, row, cats, all_tx)
        etat = {}

        def enregistrer(vals):
            # Avant la fermeture de la fenêtre (audit du 04-11-2026, T05) :
            # si l'écriture échoue, la saisie reste à l'écran.
            v_db = {k: vals[k] for k in vals if not k.startswith("_")}
            etat.update(lien=self.db.modifier_avec_liee(tx_id, v_db),
                        v=vals, v_db=v_db)

        dlg.enregistreur = enregistrer
        if dlg.exec() != QDialog.Accepted or not etat:
            return
        signaler_cote_protege(self, etat["lien"])
        # « Mémoriser » et « Opération récurrente » : comme depuis
        # Opérations (audit U01 ; avant, ignorées ici sans un mot).
        appliquer_suites(self, self.db, etat["v"], etat["v_db"])
        self.changed = True
        self._reindex()
        self._search()

    def _imprimer(self):
        """Aperçu du résultat affiché, d'où l'imprimer ou l'enregistrer en PDF."""
        ApercuRecherche(self, self.db, self).exec()


class ApercuRecherche(FenetreApercu):
    """Aperçu du résultat de la Recherche globale, dans l'ordre du tableau
    (tri par clic sur un en-tête compris). Même feuille que la liste des
    opérations de l'onglet Opérations."""

    def __init__(self, parent, db, recherche: "GlobalSearchDialog"):
        super().__init__(parent, db, "Imprimer la recherche")
        par_id = {t["id"]: t for t in recherche._resultats}
        modele = recherche.model
        lignes = []
        for r in range(modele.rowCount()):
            t = par_id.get(modele.item(r, 0).data(Qt.UserRole))
            if t is not None:
                lignes.append(t)
        criteres = ["Période : Tout l'historique"]
        saisie = recherche.edit.text()
        if saisie.strip():
            criteres.append(critere_recherche(
                saisie, recherche.champ_recherche.currentData() or "tout"))
        # Le tableau s'arrête à 500 lignes : la feuille le dit, sinon elle
        # laisserait croire que la liste est complète.
        if len(recherche._resultats) > len(lignes):
            criteres.append(
                f"Seules les {len(lignes)} premières opérations sur "
                f"{len(recherche._resultats)} sont imprimées : précisez la "
                "recherche pour les voir toutes.")
        compte = db.nom_compte() if len(db.list_comptes()) > 1 else ""
        self.browser.setHtml(html_operations(lignes, criteres, "operation",
                                             compte))

    def nom_pdf(self) -> str:
        return "recherche.pdf"
