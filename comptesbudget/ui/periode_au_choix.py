"""Fenêtre « Du … au … » de l'onglet Opérations (03-12-2026).

Un utilisateur voulait voir d'un coup les opérations d'une période qui ne
tombe ni sur un mois ni sur une année (« du 01-10 à aujourd'hui »), pour
retrouver un virement ou un chèque encaissé deux ou trois mois plus tard.
La barre du haut ne propose qu'un mois, une année ou tout l'historique, et
elle est commune à quatre onglets dont le Bilan et le Budget, qui raisonnent
en mois entiers. Cette période au choix est donc propre à l'onglet
Opérations : cette fenêtre ne fait que choisir les deux dates.
"""
import calendar
from datetime import date, timedelta
from typing import Optional

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDateEdit, QDialog, QDialogButtonBox, QFormLayout, QGridLayout, QLabel,
    QPushButton, QVBoxLayout,
)

from ..theme import T
from .dialogs import calendrier_lisible

# Libellés des raccourcis, dans l'ordre où ils s'affichent.
# « 30 derniers jours » : demandé par un utilisateur le 03-12-2026.
TRENTE_JOURS = "30 derniers jours"
TROIS_MOIS = "3 derniers mois"
# « Trimestre précédent » : demandé le 03-12-2026.
TRIMESTRE_PRECEDENT = "Trimestre précédent"
DEBUT_ANNEE = "Depuis le début de l'année"
DEBUT_MOIS = "Depuis le 1er du mois affiché"

FIN_AVANT_DEBUT = ("La date « Au » est avant la date « Du » : la période "
                   "serait vide. Choisissez une date « Au » égale ou "
                   "postérieure à la date « Du ».")


def erreur_periode(debut: date, fin: date) -> str:
    """Le message qui refuse la période, ou "" si elle est valable. Un seul
    jour (début = fin) est permis."""
    return FIN_AVANT_DEBUT if fin < debut else ""


def _reculer_de_trois_mois(jour: date) -> date:
    """Le même jour trois mois plus tôt ; le 31/05 donne le 28/02 (ou le 29)
    plutôt qu'une date qui n'existe pas."""
    mois = jour.month - 3
    annee = jour.year
    if mois < 1:
        mois += 12
        annee -= 1
    dernier = calendar.monthrange(annee, mois)[1]
    return date(annee, mois, min(jour.day, dernier))


def _trimestre_precedent(jour: date) -> tuple:
    """Le trimestre civil entier avant celui de `jour` : le 03/12/2026
    donne du 01/07/2026 au 30/09/2026 ; en janvier, d'octobre à décembre de
    l'année d'avant."""
    # Premier mois du trimestre en cours : 1, 4, 7 ou 10.
    debut_en_cours = (jour.month - 1) // 3 * 3 + 1
    mois = debut_en_cours - 3
    annee = jour.year
    if mois < 1:              # trimestre de janvier : on recule d'une année
        mois += 12
        annee -= 1
    dernier_mois = mois + 2
    dernier_jour = calendar.monthrange(annee, dernier_mois)[1]
    return date(annee, mois, 1), date(annee, dernier_mois, dernier_jour)


def raccourcis(aujourd_hui: date, period: str) -> dict:
    """Les raccourcis proposés : {libellé: (début, fin)}, tous jusqu'à
    aujourd'hui sauf « Trimestre précédent », qui finit avec ce trimestre.
    `period` est celle de la barre du haut (« all », « 2026 »
    ou « 2026-10 ») : « Depuis le 1er du mois affiché » n'existe que si la
    barre montre un mois."""
    r = {
        # 30 jours, aujourd'hui compris : du 04/11 au 03/12.
        TRENTE_JOURS: (aujourd_hui - timedelta(days=29), aujourd_hui),
        TROIS_MOIS: (_reculer_de_trois_mois(aujourd_hui), aujourd_hui),
        TRIMESTRE_PRECEDENT: _trimestre_precedent(aujourd_hui),
        DEBUT_ANNEE: (date(aujourd_hui.year, 1, 1), aujourd_hui),
    }
    if len(period) == 7:      # « AAAA-MM » : un mois est affiché en haut
        r[DEBUT_MOIS] = (date(int(period[:4]), int(period[5:7]), 1),
                         aujourd_hui)
    return r


def _qdate(d: date) -> QDate:
    return QDate(d.year, d.month, d.day)


class PeriodeAuChoixDialog(QDialog):
    """Deux dates (« Du », « Au ») avec calendrier, et cinq raccourcis.

    `period` : la période de la barre du haut (pour le raccourci « mois
    affiché ») ; `actuelle` : la période au choix déjà active, en dates ISO,
    pour rouvrir la fenêtre là où on l'a laissée."""

    def __init__(self, parent, period: str,
                 aujourd_hui: Optional[date] = None,
                 actuelle: Optional[tuple] = None):
        super().__init__(parent)
        self.setWindowTitle("Afficher les opérations d'une période au choix")
        aujourd_hui = aujourd_hui or date.today()

        v = QVBoxLayout(self)
        explication = QLabel(
            "Choisissez les deux dates, comprises dans la période. La barre "
            "du haut ne commandera plus l'onglet Opérations jusqu'à ce que "
            "vous cliquiez sur « ✕ Revenir à la barre du haut ».")
        explication.setWordWrap(True)
        v.addWidget(explication)

        # Raccourcis : un clic remplit les deux dates (on peut les retoucher).
        # Rangés par trois : sur une seule rangée, cinq boutons rendaient la
        # fenêtre plus large que les 1280 px de la charte.
        grille = QGridLayout()
        for i, (libelle, (d1, d2)) in enumerate(
                raccourcis(aujourd_hui, period).items()):
            bouton = QPushButton(libelle)
            bouton.setAutoDefault(False)     # Entrée valide, ne choisit pas
            bouton.clicked.connect(
                lambda _=False, a=d1, b=d2: self._remplir(a, b))
            grille.addWidget(bouton, i // 3, i % 3)
        grille.setColumnStretch(3, 1)        # le reste de la largeur à droite
        v.addLayout(grille)

        form = QFormLayout()
        self.debut = QDateEdit()
        self.fin = QDateEdit()
        for case in (self.debut, self.fin):
            case.setCalendarPopup(True)
            case.setDisplayFormat("dd/MM/yyyy")
            calendrier_lisible(case)
            case.dateChanged.connect(self._effacer_erreur)
        form.addRow("Du :", self.debut)
        form.addRow("Au :", self.fin)
        v.addLayout(form)

        # Message d'erreur dans la fenêtre même, en rouge de la palette :
        # la fenêtre reste ouverte pour corriger la date.
        self.lbl_erreur = QLabel()
        self.lbl_erreur.setWordWrap(True)
        self.lbl_erreur.setStyleSheet(f"color:{T['debit']}")
        self.lbl_erreur.setVisible(False)
        v.addWidget(self.lbl_erreur)

        boutons = QDialogButtonBox()
        afficher = boutons.addButton("Afficher cette période",
                                     QDialogButtonBox.AcceptRole)
        afficher.setDefault(True)
        boutons.addButton("Annuler", QDialogButtonBox.RejectRole)
        boutons.accepted.connect(self.accept)
        boutons.rejected.connect(self.reject)
        v.addWidget(boutons)

        # Départ : la période déjà choisie, sinon les trois derniers mois.
        if actuelle:
            self._remplir(date.fromisoformat(actuelle[0]),
                          date.fromisoformat(actuelle[1]))
        else:
            self._remplir(*raccourcis(aujourd_hui, period)[TROIS_MOIS])

    def _remplir(self, debut: date, fin: date):
        self.debut.setDate(_qdate(debut))
        self.fin.setDate(_qdate(fin))

    def _effacer_erreur(self):
        self.lbl_erreur.setVisible(False)

    def valeurs(self) -> tuple:
        """Les deux dates en ISO (« 2026-10-01 »)."""
        return (self.debut.date().toPython().isoformat(),
                self.fin.date().toPython().isoformat())

    def accept(self):
        """Refuse une date « Au » avant la date « Du », en disant pourquoi."""
        message = erreur_periode(self.debut.date().toPython(),
                                 self.fin.date().toPython())
        if message:
            self.lbl_erreur.setText(message)
            self.lbl_erreur.setVisible(True)
            self.fin.setFocus()
            return
        super().accept()
