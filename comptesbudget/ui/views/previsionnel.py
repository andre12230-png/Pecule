"""Vue Prévisionnel (opérations récurrentes)."""

import uuid
from calendar import monthrange
from datetime import date
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import (
    QColor, QStandardItemModel, QStandardItem, QBrush,
)
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTableView, QAbstractItemView,
    QDialog, QMessageBox, QSplitter,
)

from ...constants import (
    FREQUENCIES, type_affiche,
)
from ...accords import accorde, pluriel
from ...theme import T
from ...utils import (
    carte_a_debit_differe, est_paiement_carte, fmt_euro, fmt_euro_signe,
    fmt_date_fr, period_label, regle_debit_differe,
)
from ...database import Database
from ...recurring import (
    dates_sautees, generate_occurrences, detect_recurring_candidates,
    echeances_du_mois,
    candidats_non_couverts, _recurring_aligned_start,
)

from ..models import SORT_ROLE, EtatVide, cellule_categorie, colonnes_sans_coupure
from ..dialogs import LIBELLE_RECURRENCE_MANQUANT, RecurringDialog
from ..assistants import GenererEcheancesDialog, PrefillRecurringDialog
from ..widgets import confirmer
# Mêmes cartes, tableaux et titres que l'écran Catégories (essai moderne).
from .categories import _carte, _style_discret, _style_titre, _tableau_moderne


def _entete_de_carte(titre: QLabel, aide: QLabel, boutons) -> QHBoxLayout:
    """En-tête d'une carte : le titre et, dessous en gris, l'aide ; les
    boutons à droite, sur la même ligne."""
    noms = QVBoxLayout()
    noms.setSpacing(2)
    noms.addWidget(titre)
    noms.addWidget(aide)
    ligne = QHBoxLayout()
    ligne.setContentsMargins(12, 8, 10, 8)
    # Sans cela, la ligne hérite de l'espacement nul de la carte : les
    # boutons se touchaient.
    ligne.setSpacing(6)
    ligne.addLayout(noms, 1)
    for b in boutons:
        ligne.addWidget(b, 0, Qt.AlignVCenter)
    return ligne


class PrevisionnelView(QWidget):
    changed = Signal()

    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        v = QVBoxLayout(self)
        # Essai de design moderne (12-12-2026) : fond gris pâle, chaque
        # tableau dans une carte blanche avec son titre et ses boutons,
        # comme les Catégories. Avant : une barre de boutons en haut, des
        # titres « … : » au-dessus de tableaux nus, le total dans un encadré.
        self.setObjectName("previsionnelModerne")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(
            f"QWidget#previsionnelModerne {{ background: {T['moderne_fond']}; }}")
        v.setContentsMargins(12, 10, 12, 10)
        v.setSpacing(8)

        self.btn_new = QPushButton("➕ Nouvelle opération récurrente")
        self.btn_new.clicked.connect(self._new)
        self.btn_edit = QPushButton("✏️ Modifier")
        self.btn_edit.clicked.connect(self._edit)
        self.btn_del = QPushButton("🗑 Supprimer")
        self.btn_del.clicked.connect(self._delete)
        self.btn_mois = QPushButton("📅 Générer les échéances du mois")
        self.btn_mois.setToolTip(
            "Crée en une fois, dans les opérations, tout ce qui doit entrer "
            "sur le compte ou en sortir pendant le mois — en non pointé, à pointer "
            "au fur et à mesure des passages en banque.")
        self.btn_mois.clicked.connect(self._generer_mois)
        self.btn_prefill = QPushButton("✨ Pré-remplir depuis l'historique")
        self.btn_prefill.setToolTip(
            "Détecte les opérations récurrentes dans vos opérations passées "
            "et propose de les ajouter au prévisionnel.")
        self.btn_prefill.clicked.connect(self._prefill)

        splitter = QSplitter(Qt.Vertical)
        # Poignée invisible : on voit le fond gris entre les deux cartes, et
        # l'on peut toujours la tirer.
        splitter.setHandleWidth(12)
        splitter.setStyleSheet("QSplitter::handle { background: transparent; }")

        # Carte du haut : les opérations récurrentes et leurs boutons.
        self.titre_recurrentes = QLabel("Opérations récurrentes")
        self.titre_recurrentes.setStyleSheet(_style_titre())
        self.aide_recurrentes = QLabel(
            "Double-cliquez sur une ligne pour la modifier.")
        self.aide_recurrentes.setStyleSheet(_style_discret())
        self.carte_recurrentes = _carte("carteRecurrentes")
        tlay = QVBoxLayout(self.carte_recurrentes)
        # Un pixel sur les côtés : le trait de la carte reste visible ; en
        # bas, un peu plus, pour que l'arrondi ne soit pas mangé.
        tlay.setContentsMargins(1, 4, 1, 10)
        tlay.setSpacing(0)
        tlay.addLayout(_entete_de_carte(
            self.titre_recurrentes, self.aide_recurrentes,
            (self.btn_new, self.btn_edit, self.btn_del, self.btn_prefill)))
        self.model = QStandardItemModel(0, 7, self)
        self.model.setHorizontalHeaderLabels(
            ["Libellé", "Montant", "Catégorie", "Type", "Fréquence", "Période", "Actif"])
        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self._edit)
        # Une colonne de texte prend la place restante, les chiffres la
        # largeur de leur contenu : réglées toutes à la main, l'en-tête
        # s'arrêtait avant le bord (relecture de design du 01/10/2026).
        colonnes_sans_coupure(self.table, au_contenu=(1, 5, 6), etirable=0,
                              largeurs={2: 180, 3: 140, 4: 120})
        self.model.setSortRole(SORT_ROLE)
        # Tri de départ de A à Z. L'indicateur de Qt est décroissant par
        # défaut : le tableau s'ouvrait de Z à A (relecture de design du
        # 01/10/2026). Un tri choisi ensuite d'un clic sur l'en-tête est gardé.
        self.table.horizontalHeader().setSortIndicator(0, Qt.AscendingOrder)
        self.table.setSortingEnabled(True)
        self.table.horizontalHeader().setSortIndicatorShown(True)
        _tableau_moderne(self.table)
        tlay.addWidget(self.table, 1)
        self.etat_vide = EtatVide(
            self.table,
            "Aucune opération récurrente pour l'instant.\n« ✨ Pré-remplir "
            "depuis l'historique » les trouve dans vos relevés ; « ➕ Nouvelle "
            "opération récurrente » en ajoute une à la main.")
        splitter.addWidget(self.carte_recurrentes)

        # Carte du bas : les prévisions des 12 prochains mois.
        # « Pas cette fois-ci » : un péage sans passage, une facture
        # suspendue. Sans ce bouton, l'échéance restait attendue et comptée
        # dans les sorties à venir (20-10-2026).
        self.btn_sauter = QPushButton("⏭ Sauter cette échéance")
        self.btn_sauter.setToolTip(
            "Cette échéance ne passera pas cette fois-ci : elle sort des "
            "sorties à venir et du solde prévu. Les suivantes restent "
            "attendues. Une échéance sautée se rétablit du même bouton.")
        self.btn_sauter.clicked.connect(self._sauter_ou_retablir)
        self.titre_previsions = QLabel("Prévisions des 12 prochains mois")
        self.titre_previsions.setStyleSheet(_style_titre())
        self.aide_previsions = QLabel(
            "Ce qui doit passer sur le compte, d'après les opérations "
            "récurrentes actives.")
        self.aide_previsions.setStyleSheet(_style_discret())
        self.carte_previsions = _carte("cartePrevisions")
        blay = QVBoxLayout(self.carte_previsions)
        blay.setContentsMargins(1, 4, 1, 10)
        blay.setSpacing(0)
        blay.addLayout(_entete_de_carte(
            self.titre_previsions, self.aide_previsions,
            (self.btn_sauter, self.btn_mois)))
        self.forecast_model = QStandardItemModel(0, 4, self)
        self.forecast_model.setHorizontalHeaderLabels(
            ["Date prévue", "Libellé", "Montant", "Catégorie"])
        self.forecast_table = QTableView()
        self.forecast_table.setModel(self.forecast_model)
        self.forecast_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.forecast_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.forecast_table.selectionModel().selectionChanged.connect(
            self._maj_bouton_sauter)
        self.forecast_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.forecast_table.verticalHeader().setVisible(False)
        self.forecast_table.setAlternatingRowColors(True)
        colonnes_sans_coupure(self.forecast_table, au_contenu=(0, 2), etirable=1,
                              largeurs={3: 180})
        self.forecast_model.setSortRole(SORT_ROLE)
        # Tri de départ : de la plus proche échéance à la plus lointaine.
        # L'indicateur de Qt est décroissant par défaut : la liste commençait
        # dans un an. Un tri choisi ensuite d'un clic sur l'en-tête est gardé.
        self.forecast_table.horizontalHeader().setSortIndicator(0, Qt.AscendingOrder)
        self.forecast_table.setSortingEnabled(True)
        self.forecast_table.horizontalHeader().setSortIndicatorShown(True)
        _tableau_moderne(self.forecast_table)
        blay.addWidget(self.forecast_table, 1)
        self.etat_vide_prevision = EtatVide(
            self.forecast_table,
            "Rien de prévu : les prévisions viennent des opérations "
            "récurrentes, ci-dessus.")

        # Le total, en bas de la carte, sous un trait fin (avant : dans un
        # encadré bleu, sous la carte).
        self.summary = QLabel("")
        self.summary.setWordWrap(True)
        self.summary.setStyleSheet(
            f"background: transparent; color: {T['moderne_titre']}; "
            f"border-top: 1px solid {T['moderne_bord']}; "
            "padding: 8px 12px 0px 12px;")
        blay.addWidget(self.summary)

        splitter.addWidget(self.carte_previsions)
        splitter.setSizes([300, 400])
        v.addWidget(splitter)

    def refresh(self):
        recs = [dict(r) for r in self.db.list_recurring()]
        freq_lbl = dict(FREQUENCIES)

        self.table.setSortingEnabled(False)
        self.model.setRowCount(0)
        for r in recs:
            row = [
                QStandardItem(r["libelle"]),
                QStandardItem(fmt_euro_signe(r["montant"])),
                cellule_categorie(r["categorie"]),
                QStandardItem(type_affiche(r["type"])),
                QStandardItem(freq_lbl.get(r["frequency"], r["frequency"])),
                # « du … au … » plutôt qu'une flèche (charte, 30/09/2026).
                QStandardItem(
                    f"du {fmt_date_fr(r['start_date'])} au {fmt_date_fr(r['end_date'])}"
                    if r["end_date"] else f"depuis le {fmt_date_fr(r['start_date'])}"),
                QStandardItem("✔" if r["actif"] else ""),
            ]
            row[1].setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            row[1].setForeground(QBrush(QColor(T["debit"] if r["montant"] < 0 else T["credit"])))
            row[6].setTextAlignment(Qt.AlignCenter)
            tris = [r["libelle"].lower(), r["montant"], r["categorie"].lower(),
                    (r["type"] or "").lower(), r["frequency"], r["start_date"],
                    1 if r["actif"] else 0]
            for it, tri in zip(row, tris):
                it.setData(r["id"], Qt.UserRole)
                it.setData(tri, SORT_ROLE)
            self.model.appendRow(row)

        self.table.setSortingEnabled(True)

        # Prévisions : la fin du mois en cours, puis 12 mois pleins. Le calcul
        # s'arrêtait à la fin du mois PRÉCÉDENT l'an prochain (le 31/08/2027
        # un 23/09/2026) : il manquait presque un mois (audit du 23/09/2026).
        auj = date.today()
        until = date(auj.year + 1, auj.month,
                     monthrange(auj.year + 1, auj.month)[1])
        # Chaque prévision porte un état : "" (à venir), "retard" (du mois en
        # cours, datée d'avant aujourd'hui et toujours sans opération) ou
        # "sautee" (« pas cette fois-ci », 20-10-2026). Les deux derniers
        # apparaissent ici pour pouvoir être sautés ou rétablis d'un clic.
        events: list[tuple[date, dict, str]] = []
        # Une échéance déjà saisie ou déjà passée en banque n'est plus une
        # prévision : la compter encore la comptait deux fois (contrôle du
        # 16-12-2026). Même rapprochement que « Générer les échéances »,
        # mois par mois sur toute la période affichée.
        txs = [dict(t) for t in self.db.list_tx()]
        deja = set()
        an, mois = auj.year, auj.month
        while (an, mois) <= (until.year, until.month):
            deja |= {(e["rec_id"], e["date"])
                     for e in echeances_du_mois(recs, txs, an, mois)
                     if e["_deja"]}
            an, mois = (an + 1, 1) if mois == 12 else (an, mois + 1)
        for r in recs:
            if not r["actif"]:
                continue
            for d in generate_occurrences(r, until):
                if d >= auj and (r["id"], d.isoformat()) not in deja:
                    events.append((d, r, ""))
            debut_mois = auj.replace(day=1).isoformat()
            for s in dates_sautees(r):
                if debut_mois <= s <= until.isoformat():
                    try:
                        events.append((date.fromisoformat(s), r, "sautee"))
                    except ValueError:
                        pass          # date abîmée : ignorée, comme au calcul
        par_id = {r["id"]: r for r in recs}
        for e in echeances_du_mois(recs, txs, auj.year, auj.month):
            if not e["_deja"] and e["_passee"] and e["rec_id"] in par_id:
                events.append((date.fromisoformat(e["date"]),
                               par_id[e["rec_id"]], "retard"))
        events.sort(key=lambda x: x[0])

        self.forecast_table.setSortingEnabled(False)
        self.forecast_model.setRowCount(0)
        total_pos = total_neg = 0.0
        suffixes = {"": "", "retard": "  — en retard",
                    "sautee": "  — sautée cette fois-ci"}
        for d, r, etat in events:
            if etat != "sautee":
                total_pos += r["montant"] if r["montant"] > 0 else 0
                total_neg += r["montant"] if r["montant"] < 0 else 0
            row = [
                QStandardItem(fmt_date_fr(d.isoformat())),
                QStandardItem(r["libelle"] + suffixes[etat]),
                QStandardItem(fmt_euro_signe(r["montant"])),
                cellule_categorie(r["categorie"]),
            ]
            row[2].setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            row[2].setForeground(QBrush(QColor(T["debit"] if r["montant"] < 0 else T["credit"])))
            if etat == "sautee":
                # En italique : elle ne compte plus, mais reste visible pour
                # être rétablie. Pas de gris : sélectionnée, la ligne devenait
                # illisible (gris sur la couleur de sélection).
                for it in row[:3]:
                    police = it.font()
                    police.setItalic(True)
                    it.setFont(police)
            for it, tri in zip(row, [d.isoformat(), r["libelle"].lower(),
                                     r["montant"], r["categorie"].lower()]):
                it.setData(tri, SORT_ROLE)
                it.setData((r["id"], d.isoformat(), etat), Qt.UserRole)
            self.forecast_model.appendRow(row)

        self.forecast_table.setSortingEnabled(True)
        self._maj_bouton_sauter()

        n = sum(1 for _d, _r, etat in events if etat != "sautee")
        self.summary.setText(
            f"{pluriel(n, 'occurrence', 'occurrences')} "
            f"{accorde(n, 'prévue', 'prévues')} jusqu'au {fmt_date_fr(until.isoformat())}  —  "
            f"Entrées : {fmt_euro(total_pos)}  ·  Sorties : {fmt_euro(total_neg)}  ·  "
            f"Net : {fmt_euro(total_pos + total_neg)}"
        )

    def _prevision_choisie(self) -> Optional[tuple]:
        """(id de la récurrence, date, état) de la prévision sélectionnée."""
        idx = self.forecast_table.currentIndex()
        if not idx.isValid() or not self.forecast_table.selectionModel().hasSelection():
            return None
        return self.forecast_model.item(idx.row(), 0).data(Qt.UserRole)

    def _maj_bouton_sauter(self, *_):
        """Le bouton dit ce qu'il fera : sauter, ou rétablir une échéance
        déjà sautée. Grisé tant qu'aucune prévision n'est choisie."""
        choix = self._prevision_choisie()
        self.btn_sauter.setEnabled(choix is not None)
        self.btn_sauter.setText(
            "↩ Rétablir cette échéance" if choix and choix[2] == "sautee"
            else "⏭ Sauter cette échéance")

    def _sauter_ou_retablir(self):
        choix = self._prevision_choisie()
        if not choix:
            return
        rec_id, d, etat = choix
        if etat == "sautee":
            self.db.retablir_echeance(rec_id, d)
        else:
            self.db.sauter_echeance(rec_id, d)
        self.refresh()
        self.changed.emit()

    def _selected_id(self) -> Optional[str]:
        idx = self.table.currentIndex()
        if not idx.isValid():
            return None
        return self.model.item(idx.row(), 0).data(Qt.UserRole)

    def _new(self):
        cats = self.db.categories_proposees()
        all_tx = [dict(r) for r in self.db.list_tx()]
        dlg = RecurringDialog(self, None, cats, all_tx)
        if dlg.exec() != QDialog.Accepted:
            return
        v = dlg.values()
        if not v["libelle"]:
            QMessageBox.warning(self, "Libellé manquant", LIBELLE_RECURRENCE_MANQUANT)
            return
        v["id"] = str(uuid.uuid4())
        self.db.insert_recurring(v)
        self.refresh()
        self.changed.emit()

    def _edit(self):
        rid = self._selected_id()
        if not rid:
            return
        row = next((dict(r) for r in self.db.list_recurring() if r["id"] == rid), None)
        if not row:
            return
        cats = self.db.categories_proposees()
        all_tx = [dict(r) for r in self.db.list_tx()]
        dlg = RecurringDialog(self, row, cats, all_tx)
        if dlg.exec() != QDialog.Accepted:
            return
        self.db.update_recurring(rid, dlg.values())
        self.refresh()
        self.changed.emit()

    def _delete(self):
        rid = self._selected_id()
        if not rid:
            return
        rec = next((dict(r) for r in self.db.list_recurring() if r["id"] == rid), None)
        if not rec:
            return
        if not confirmer(
                self, "Supprimer l'opération récurrente",
                f"Supprimer l'opération récurrente « {rec['libelle']} » "
                f"({fmt_euro(rec['montant'])}) ?\n\n"
                "Elle disparaît du prévisionnel. Les opérations déjà "
                "enregistrées ne sont pas touchées.",
                action="Supprimer", garder="Garder", danger=True):
            return
        self.db.delete_recurring(rid)
        self.refresh()
        self.changed.emit()

    # ── Génération des échéances d'un mois ──────────────────────────
    def _mois_proposes(self) -> list[str]:
        """Mois en cours et les deux suivants, au format « AAAA-MM »."""
        d = date.today().replace(day=1)
        out = []
        for _ in range(3):
            out.append(d.isoformat()[:7])
            d = date(d.year + 1, 1, 1) if d.month == 12 else date(d.year, d.month + 1, 1)
        return out

    def _echeances(self, mois_iso: str) -> list[dict]:
        """Échéances attendues pour un mois, relues à chaque fois : le
        dialogue doit refléter la base même si elle a changé entre-temps."""
        recs = [dict(r) for r in self.db.list_recurring()]
        txs = [dict(r) for r in self.db.list_tx()]
        return echeances_du_mois(recs, txs, int(mois_iso[:4]), int(mois_iso[5:7]))

    def _creer_operations(self, echeances: list[dict]) -> int:
        """Enregistre les échéances retenues en opérations NON pointées.

        Le drapeau « prevue » les distingue d'une opération réellement passée
        en banque : il permet de les afficher à part (⏳) et, à l'import du
        relevé, de les compléter au lieu d'ajouter une seconde ligne."""
        # Seule une carte à DÉBIT DIFFÉRÉ reporte l'échéance ; sur une carte à
        # débit immédiat, elle sort le jour même (même règle que le Bilan).
        txs = [dict(r) for r in self.db.list_tx()]
        differe = carte_a_debit_differe(txs)
        dater_carte = regle_debit_differe(txs)
        with self.db.batch():
            for e in echeances:
                # Une échéance payée par carte à débit différé n'atteint le
                # compte qu'au prélèvement groupé du mois suivant
                # (cf. date_debit_differe).
                est_carte = differe and est_paiement_carte(e["type"])
                self.db.insert_tx({
                    "id":          str(uuid.uuid4()),
                    "date":        e["date"],
                    "date_valeur": dater_carte(e["date"]) if est_carte
                                   else e["date"],
                    "libelle":     e["libelle"],
                    "libelle_op":  e["libelle"],
                    "reference":   "",
                    "type":        e["type"],
                    "categorie":   e["categorie"],
                    "sous_cat":    e["sous_cat"],
                    "info":        "",
                    "montant":     e["montant"],
                    "pointee":     0,
                    "prevue":      1,
                })
        return len(echeances)

    def _generer_mois(self):
        """Crée en opérations non pointées ce qui doit tomber dans le mois."""
        if not self.db.list_recurring():
            QMessageBox.information(
                self, "Échéances du mois",
                "Le prévisionnel est vide : définissez d'abord vos opérations "
                "récurrentes (ou utilisez « ✨ Pré-remplir depuis l'historique »).")
            return

        mois_courant = date.today().isoformat()[:7]
        dlg = GenererEcheancesDialog(
            self, self._echeances, mois_courant, self._mois_proposes())
        if dlg.exec() != QDialog.Accepted:
            return
        choisies = dlg.selected()
        mois_iso = dlg.mois()
        if not choisies:
            QMessageBox.information(
                self, "Échéances du mois",
                "Aucune échéance cochée : rien n'a été créé.")
            return

        n = self._creer_operations(choisies)

        QMessageBox.information(
            self, "Échéances du mois",
            f"{pluriel(n, 'opération', 'opérations')} "
            f"{accorde(n, 'créée', 'créées')} pour {period_label(mois_iso)}, "
            "non pointées : elles n'entrent pas dans le solde en banque.\n\n"
            "Retrouvez-les dans l'écran Opérations, repérées par ⏳ "
            "(filtre « Échéances prévues »).\n\n"
            "Au prochain import de relevé, chacune sera complétée avec les "
            "informations réelles de la banque et pointée automatiquement — "
            "même si la date ou le montant ne tombent pas exactement juste.")
        self.refresh()
        self.changed.emit()

    def _prefill(self):
        """Détecte les récurrences dans l'historique et propose de les ajouter."""
        txs = [dict(r) for r in self.db.list_tx()]
        if not txs:
            QMessageBox.information(
                self, "Historique vide",
                "Aucune opération dans l'historique : importez d'abord un relevé.")
            return

        candidates = detect_recurring_candidates(txs)

        # Évite de re-proposer ce qui existe déjà, y compris sous un ancien
        # nom (même montant, même jour) : cf. incident du 23/09/2026.
        candidates = candidats_non_couverts(
            candidates, [dict(r) for r in self.db.list_recurring()])

        if not candidates:
            QMessageBox.information(
                self, "Rien de nouveau à ajouter",
                "Aucune nouvelle opération récurrente détectée "
                "(ou elles sont déjà toutes dans le prévisionnel).")
            return

        dlg = PrefillRecurringDialog(self, candidates)
        if dlg.exec() != QDialog.Accepted:
            return
        chosen = dlg.selected()
        if not chosen:
            return

        today = date.today()
        n = 0
        with self.db.batch():
            for c in chosen:
                rec = {
                    "id":           str(uuid.uuid4()),
                    "libelle":      c["libelle"],
                    "montant":      c["montant"],
                    "categorie":    c["categorie"],
                    "sous_cat":     c.get("sous_cat", ""),
                    "type":         c.get("type", ""),
                    "frequency":    c["frequency"],
                    "day_of_month": c["day_of_month"],
                    "start_date":   _recurring_aligned_start(
                                        c["frequency"], c["day_of_month"], today
                                    ).isoformat(),
                    "end_date":     None,
                    "actif":        1,
                }
                self.db.insert_recurring(rec)
                n += 1

        QMessageBox.information(
            self, "Prévisionnel complété",
            f"{pluriel(n, 'opération', 'opérations')} "
            f"{accorde(n, 'récurrente', 'récurrentes')} "
            f"{accorde(n, 'ajoutée', 'ajoutées')} au prévisionnel.")
        self.refresh()
        self.changed.emit()
