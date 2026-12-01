"""Fenêtre « Rapprocher des factures » : relie en une fois les factures d'un
dossier (PDF ou images) aux opérations du compte.

Pécule lit la date et le montant dans le NOM de chaque fichier
(« Boutique_2026-03-01_120,00EUR.pdf »), cherche l'opération de même montant à
une date voisine, et PROPOSE. Rien n'est joint sans que l'utilisateur ait
coché la ligne : une suggestion n'est jamais appliquée d'office."""
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QDialog, QDialogButtonBox, QHeaderView,
    QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout,
)

from .. import pieces
from ..accords import pluriel
from ..erreurs import erreur_en_clair
from ..theme import T
from ..utils import fmt_date_fr, fmt_euro
from .widgets import boutons_enregistrer_annuler

COL_COCHE, COL_FICHIER, COL_FACTURE, COL_OPERATION = range(4)


def texte_operation(op) -> str:
    """Une opération en une ligne : date, libellé, montant."""
    return (f"{fmt_date_fr(op['date'])} · {op['libelle']} · "
            f"{fmt_euro(op['montant'])}")


def texte_proposition(prop) -> str:
    """Une proposition en une ligne, pour la liste déroulante."""
    ops = prop["operations"]
    if prop["genre"] == "plusieurs fois":
        texte = (f"Payée en {len(ops)} fois : {len(ops)} × "
                 f"{fmt_euro(-ops[0]['montant'])}, du "
                 f"{fmt_date_fr(ops[0]['date'])} au {fmt_date_fr(ops[-1]['date'])}")
        if prop.get("frais"):
            texte += f" (dont {fmt_euro(prop['frais'])} de frais)"
        return texte
    if prop["genre"] == "groupé":
        n = len(prop.get("avec", []))
        return (f"{texte_operation(ops[0])} — payée avec "
                f"{pluriel(n, 'autre facture', 'autres factures')} du même jour")
    return texte_operation(ops[0])


def bulle_proposition(prop) -> str:
    """Le détail au survol : chaque échéance, ou les factures payées ensemble."""
    ops = prop["operations"]
    if prop["genre"] == "plusieurs fois":
        return "Échéances :\n" + "\n".join(texte_operation(op) for op in ops)
    if prop["genre"] == "groupé":
        return ("Un seul débit pour plusieurs factures, avec :\n"
                + "\n".join(prop.get("avec", [])))
    return texte_operation(ops[0])


class RapprocherFacturesDialog(QDialog):
    """Tableau des factures du dossier, une ligne par fichier."""

    def __init__(self, parent, db, dossier):
        super().__init__(parent)
        self.db = db
        self.dossier = Path(dossier)
        self.setWindowTitle("Rapprocher des factures")
        self.setMinimumWidth(760)
        self.setMinimumHeight(420)
        self.nb_jointes = 0

        v = QVBoxLayout(self)
        self.lbl_intro = QLabel(
            f"Dossier : {self.dossier}\n"
            "Pécule a cherché, pour chaque facture, l'opération du compte de "
            "même montant à une date proche, puis un paiement en 3 ou 4 fois, "
            "puis un débit qui paie plusieurs factures du même jour. Cochez "
            "les liens à créer : rien n'est joint sans votre coche.")
        self.lbl_intro.setWordWrap(True)
        v.addWidget(self.lbl_intro)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(
            ["Joindre", "Facture", "Date et montant lus", "Opération"])
        self.table.setSelectionMode(QAbstractItemView.NoSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        h = self.table.horizontalHeader()
        h.setSectionResizeMode(COL_COCHE, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(COL_FICHIER, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(COL_FACTURE, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(COL_OPERATION, QHeaderView.Stretch)
        v.addWidget(self.table, 1)

        self.lbl_etat = QLabel()
        self.lbl_etat.setWordWrap(True)
        self.lbl_etat.setStyleSheet(f"color:{T['texte_discret']}")
        v.addWidget(self.lbl_etat)

        self.btns = boutons_enregistrer_annuler()
        self.btn_ok = self.btns.button(QDialogButtonBox.Ok)
        self.btn_ok.setText("Joindre les factures cochées")
        self.btns.accepted.connect(self.joindre)
        self.btns.rejected.connect(self.reject)
        v.addWidget(self.btns)

        self._remplir()

    # ── contenu ─────────────────────────────────────────────────
    def _remplir(self):
        """Toutes les opérations du compte (pas seulement la période affichée)
        servent de candidates."""
        ops = [dict(r) for r in self.db.list_tx()]
        propositions = pieces.rapprocher_dossier(
            self.dossier, ops, self.db.tx_ids_avec_pieces(),
            jointes=self.db.empreintes_jointes())
        par_id = {op["id"]: op for op in ops}
        self.table.setRowCount(len(propositions))
        # État de chaque ligne : « proposée », « sans » (rien trouvé) ou
        # « complète » (déjà jointe, rien à ajouter).
        self._etats = []
        for i, p in enumerate(propositions):
            choix = [] if p["complete"] else p["propositions"]
            self._etats.append("complète" if p["complete"]
                               else "proposée" if choix else "sans")
            coche = QTableWidgetItem()
            coche.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            sur = len(choix) == 1
            coche.setCheckState(Qt.Checked if sur else Qt.Unchecked)
            if not choix:
                coche.setFlags(Qt.NoItemFlags)       # rien à relier
            self.table.setItem(i, COL_COCHE, coche)

            nom = QTableWidgetItem(p["fichier"].name)
            nom.setToolTip(str(p["fichier"]))
            nom.setData(Qt.UserRole, str(p["fichier"]))
            self.table.setItem(i, COL_FICHIER, nom)

            if p["date"]:
                lu = f"{fmt_date_fr(p['date'])} · {fmt_euro(p['montant'])}"
            else:
                lu = "nom non reconnu"
            self.table.setItem(i, COL_FACTURE, QTableWidgetItem(lu))

            combo = QComboBox()
            deja = p["deja_jointe"]
            if p["complete"]:
                # Déjà jointe : on le dit, au lieu de « aucune opération ».
                ou = [par_id[t] for t in deja if t in par_id]
                combo.addItem("déjà jointe : " + (
                    texte_operation(ou[0]) if len(ou) == 1
                    else pluriel(len(deja), "opération")), None)
                combo.setToolTip("\n".join(texte_operation(o) for o in ou))
                combo.setEnabled(False)
            elif choix:
                for prop in choix:
                    # Donnée du choix : les identifiants des opérations à
                    # relier, séparés par des virgules (4 pour un « 4 fois »).
                    texte = texte_proposition(prop)
                    n_deja = sum(1 for op in prop["operations"]
                                 if op["id"] in deja)
                    if n_deja:
                        texte += (f" — déjà jointe à {n_deja} sur "
                                  f"{len(prop['operations'])}")
                    combo.addItem(texte, ",".join(
                        op["id"] for op in prop["operations"]))
                    combo.setItemData(combo.count() - 1,
                                      bulle_proposition(prop), Qt.ToolTipRole)
                combo.setToolTip(bulle_proposition(choix[0]))
                if len(choix) > 1:
                    # Plusieurs lignes possibles : on ne choisit pas pour lui.
                    combo.insertItem(0, "— choisissez l'opération —", None)
                    combo.setCurrentIndex(0)
            else:
                combo.addItem("aucune opération trouvée", None)
                combo.setEnabled(False)
            combo.currentIndexChanged.connect(self._maj_etat)
            self.table.setCellWidget(i, COL_OPERATION, combo)
        self.table.itemChanged.connect(self._maj_etat)
        self._maj_etat()

    def _choix(self):
        """[(chemin du fichier, [ids des opérations])] des lignes cochées."""
        choix = []
        for i in range(self.table.rowCount()):
            coche = self.table.item(i, COL_COCHE)
            if coche is None or coche.checkState() != Qt.Checked:
                continue
            combo = self.table.cellWidget(i, COL_OPERATION)
            ids = combo.currentData()
            if ids:
                choix.append((self.table.item(i, COL_FICHIER).data(Qt.UserRole),
                              ids.split(",")))
        return choix

    def _maj_etat(self, *_):
        n = len(self._choix())
        total = self.table.rowCount()
        sans = self._etats.count("sans")
        completes = self._etats.count("complète")
        self.btn_ok.setEnabled(n > 0)
        if not total:
            self.lbl_etat.setText("Aucune facture (PDF ou image) dans ce dossier.")
            return
        texte = (f"{pluriel(n, 'facture cochée', 'factures cochées')} sur "
                 f"{total}.")
        if sans:
            texte += (f" {pluriel(sans, 'facture')} sans opération trouvée : "
                      "à joindre à la main (clic droit sur l'opération, "
                      "« Joindre une facture »).")
        if completes:
            texte += f" {pluriel(completes, 'facture')} déjà jointe" + (
                "s." if completes > 1 else ".")
        self.lbl_etat.setText(texte)

    # ── action ──────────────────────────────────────────────────
    def joindre(self):
        """Joint les lignes cochées ; une erreur sur un fichier n'arrête pas
        les autres, et elle est dite à la fin."""
        from PySide6.QtWidgets import QMessageBox
        erreurs = []
        with self.db.batch():
            for chemin, ids in self._choix():
                try:
                    # Paiement en plusieurs fois : la facture va à chaque
                    # échéance (une copie par échéance, retirable une à une).
                    for tx_id in ids:
                        self.db.ajouter_piece(tx_id, chemin)
                    self.nb_jointes += 1
                except (OSError, ValueError) as e:
                    erreurs.append(f"{Path(chemin).name} : {erreur_en_clair(e)}")
        if erreurs:
            QMessageBox.warning(
                self, "Certaines factures n'ont pas pu être jointes",
                "\n".join(erreurs[:10]))
        self.accept()
