"""Recherche globale (Ctrl+F)."""


from PySide6.QtCore import QEvent, Qt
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
    CHAMPS, correspond, critere_recherche, mots_cherches,
    remplir_menu_champs, texte_cherche,
)

from .models import (
    PART_ROLE, TxTableModel, charger_en_conservant_le_tri, clic_deplie,
    colonnes_des_operations,
)
from .dialogs import TxDialog, signaler_cote_protege, signaler_parts_ajustees
from .impression import FenetreApercu, html_operations
from .suites_saisie import appliquer_suites
from .widgets import HAUTEUR_RECHERCHE, LARGEUR_RECHERCHE, taille_dans_l_ecran

class GlobalSearchDialog(QDialog):
    """Recherche dans TOUT l'historique, sans tenir compte de la période
    affichée : libellé, note, référence, catégorie, sous-catégorie, type,
    date (jj/mm/aaaa) et montant (virgule ou point). Plusieurs mots = tous
    requis. Double-clic, Entrée ou « Modifier… » sur un résultat pour
    modifier l'opération."""

    # Lignes affichées au plus : au-delà, le tableau ralentirait la frappe.
    # Ce sont les plus récentes ; le bas de la fenêtre le dit toujours.
    LIMITE = 500

    def __init__(self, parent, db: Database):
        super().__init__(parent)
        self.db = db
        self.changed = False
        self.setWindowTitle("🔎 Recherche globale")
        taille_dans_l_ecran(self, LARGEUR_RECHERCHE, HAUTEUR_RECHERCHE)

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
        # Comme dans l'onglet Opérations : un clic sur « ▸ ✂ 2 catégories »
        # montre les parts de l'opération ventilée, un second les cache.
        self.model.depliable = True
        self._affichees = []
        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self._edit_tx)
        self.table.clicked.connect(self._clic)
        # Entrée sur la liste ouvre aussi l'opération, comme dans l'onglet
        # Opérations (audit indépendant du 04-11-2026, U02 : avant, seule la
        # souris le permettait). Filtre d'événements plutôt que raccourci :
        # Entrée dans le champ de recherche garde son rôle (relancer).
        self.table.installEventFilter(self)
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
        # Le texte peut être long (limite des 500 lignes) : il passe à la
        # ligne plutôt que d'élargir la fenêtre de force.
        self.lbl.setWordWrap(True)
        foot.addWidget(self.lbl, 1)
        self.b_modifier = QPushButton("✏ Modifier…")
        self.b_modifier.setToolTip(
            "Modifie l'opération choisie dans la liste.\n"
            "Aussi : double-clic, ou Entrée sur la liste.")
        self.b_modifier.setAutoDefault(False)
        self.b_modifier.setDefault(False)
        self.b_modifier.setEnabled(False)
        self.b_modifier.clicked.connect(
            lambda: self._edit_tx(self.table.currentIndex()))
        foot.addWidget(self.b_modifier)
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

        self.table.selectionModel().currentRowChanged.connect(
            lambda courant, _avant: self.b_modifier.setEnabled(
                courant.isValid()))

        self._reindex()
        self._search()
        self.edit.setFocus()

    def eventFilter(self, objet, evenement):
        """Entrée (ou Entrée du pavé) sur la liste : modifier la ligne."""
        if (objet is self.table and evenement.type() == QEvent.KeyPress
                and evenement.key() in (Qt.Key_Return, Qt.Key_Enter)
                and self.table.currentIndex().isValid()):
            self._edit_tx(self.table.currentIndex())
            return True
        return super().eventFilter(objet, evenement)

    def _reindex(self):
        self._rows = [dict(r) for r in self.db.list_tx()]
        # Opérations ventilées : leurs parts sous la clé « _parts », comme
        # dans la liste des Opérations (le tableau affiche « ✂ 2 catégories »
        # et la recherche trouve aussi les catégories des parts).
        parts = self.db.parts_par_operation()
        # Factures jointes : 📎 devant le libellé, comme dans la liste des
        # Opérations (le champ « a_pieces » sert seulement à l'affichage).
        avec_pieces = self.db.tx_ids_avec_pieces()
        for t in self._rows:
            if t["id"] in parts:
                t["_parts"] = parts[t["id"]]
            t["a_pieces"] = t["id"] in avec_pieces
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
            # La règle commune (montant exact compris), avec le texte déjà
            # préparé par _reindex.
            res = [t for t, texte in self._textes[champ]
                   if correspond(t, words, champ, globale=True, texte=texte)]
        else:
            res = list(self._rows)
        res.sort(key=lambda t: t.get("date", ""), reverse=True)
        self._resultats = res
        shown = res[:self.LIMITE]
        self._affichees = shown
        charger_en_conservant_le_tri(self.table, self.model, shown)
        self.b_modifier.setEnabled(self.table.currentIndex().isValid())
        total = sum(t.get("montant", 0) for t in res)
        # Au-delà de la limite, toujours le dire, recherche vide comprise :
        # un tri par colonne ne porte que sur les lignes affichées et pouvait
        # passer pour un classement de tout l'historique (audit U02).
        limite = len(res) > self.LIMITE
        if words:
            n = len(res)
            texte = (f"{pluriel(n, 'opération', 'opérations')} "
                     f"{accorde(n, 'trouvée', 'trouvées')} — total "
                     f"{fmt_euro(total)}")
            if limite:
                texte += (f" — seules les {self.LIMITE} plus récentes sont "
                          "affichées, et le tri ne porte que sur elles : "
                          "précisez la recherche pour voir les autres")
        else:
            n = len(self._rows)
            texte = f"{pluriel(n, 'opération', 'opérations')} dans l'historique"
            if limite:
                texte += (f" — les {self.LIMITE} plus récentes sont affichées, "
                          "et le tri ne porte que sur elles")
            texte += " — tapez pour filtrer"
        self.lbl.setText(texte)

    def _clic(self, index):
        """Clic sur la catégorie d'une opération ventilée : déplie ou replie."""
        clic_deplie(self.table, self.model, index, self._affichees)

    def _edit_tx(self, index):
        if not index.isValid():
            return
        tx_id = self.model.item(index.row(), 0).data(Qt.UserRole)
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
        signaler_parts_ajustees(self, parts_avant, self.db.parts_de(tx_id))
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
            # Les lignes des parts (opération dépliée) ne s'impriment pas.
            if modele.item(r, 0).data(PART_ROLE):
                continue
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
