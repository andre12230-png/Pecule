"""Widgets partagés (sélecteur de période, champ de montant)."""

import os
import re
from datetime import date

from PySide6.QtCore import QStandardPaths, Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QDialog, QDialogButtonBox,
    QLabel, QComboBox, QDoubleSpinBox, QCheckBox, QPushButton, QMessageBox,
    QInputDialog,
)

from .. import theme
from ..utils import (
    MOIS_TOUS, _mois_des_transactions, annee_de_periode, annees_disponibles,
    mois_disponibles, nom_mois_fr, period_label, periode_voisine,
)


# ─────────────── Taille d'ouverture des grandes fenêtres ───────────────────
# L'aperçu du rapport du mois (760 × 640) et la Recherche globale (1 000 px)
# s'ouvraient trop étroits : libellés et catégories coupés, rapport à faire
# défiler (contrôle du 16-12-2026). Elles s'ouvrent plus grandes, sans
# jamais dépasser 90 % de l'écran (portable 1366 × 768).
LARGEUR_APERCU, HAUTEUR_APERCU = 920, 820
LARGEUR_RECHERCHE, HAUTEUR_RECHERCHE = 1280, 700
PART_DE_L_ECRAN = 0.9


def taille_dans_l_ecran(fenetre, largeur: int, hauteur: int) -> None:
    """Donne à `fenetre` la taille voulue, réduite s'il le faut à 90 % de
    l'écran où elle s'ouvre (celui de sa fenêtre parente, sinon l'écran
    principal)."""
    from PySide6.QtGui import QGuiApplication
    parent = fenetre.parentWidget()
    ecran = (parent.screen() if parent is not None else None) \
        or QGuiApplication.primaryScreen()
    if ecran is not None:
        zone = ecran.availableGeometry()
        largeur = min(largeur, int(zone.width() * PART_DE_L_ECRAN))
        hauteur = min(hauteur, int(zone.height() * PART_DE_L_ECRAN))
    fenetre.resize(largeur, hauteur)


# ─────────────── Dernier dossier choisi ────────────────────────────────────
# « Importer un relevé » et « Fusionner un export » s'ouvraient dans le
# dossier de lancement du programme (contrôle du 16-12-2026). Le dossier du
# dernier fichier choisi est retenu dans les préférences de Pécule (comme le
# thème, hors de comptes.db) et reproposé, même après un redémarrage.
CLE_DOSSIERS = "dossiers/"


def dossier_par_defaut(emplacement) -> str:
    """Un dossier de Windows (Documents, Téléchargements…), par
    QStandardPaths ; le dossier personnel s'il n'existe pas."""
    dossier = QStandardPaths.writableLocation(emplacement)
    return dossier if dossier and os.path.isdir(dossier) \
        else os.path.expanduser("~")


def dossier_retenu(cle: str, secours: str) -> str:
    """Le dossier retenu sous `cle`, s'il existe encore ; sinon `secours`."""
    valeur = theme.preferences().value(CLE_DOSSIERS + cle)
    if isinstance(valeur, str) and valeur and os.path.isdir(valeur):
        return os.path.normpath(valeur)
    return secours


def retenir_dossier(cle: str, chemin_fichier: str) -> None:
    """Retient le dossier du fichier choisi, pour la prochaine fois."""
    if chemin_fichier:
        reglages = theme.preferences()
        reglages.setValue(CLE_DOSSIERS + cle,
                          os.path.dirname(os.path.normpath(chemin_fichier)))
        reglages.sync()


def chemin_lisible(chemin: str) -> str:
    """Un chemin écrit comme Windows l'écrit (« C:\\Users\\… ») : les
    fenêtres de Qt rendent des « / » (contrôle du 16-12-2026)."""
    return os.path.normpath(chemin) if chemin else chemin


class MontantSpinBox(QDoubleSpinBox):
    """Champ de montant qui accepte le POINT autant que la virgule.

    En français, Qt n'attend que la virgule comme séparateur décimal : taper
    « 12.50 » — le point du pavé numérique — était refusé, le champ restait
    bloqué sur « 12 ». Le point est donc accepté, et c'est le texte complet
    qui dit ce qu'il signifie :

      - s'il y a aussi une virgule, le point sépare les milliers
        (« 1.234,56 » → 1 234,56) ;
      - s'il est suivi de plus de chiffres que de décimales permises, aussi
        (« 1.234 » → 1 234) ;
      - sinon c'est la virgule décimale (« 12.5 » → 12,50).

    Les milliers s'affichent séparés (« 1 850,00 € »), comme partout ailleurs
    dans l'application (audit de design du 04/10/2026)."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setGroupSeparatorShown(True)

    def focusInEvent(self, event):
        """En arrivant dans le champ (clic ou Tab), tout le montant est
        sélectionné : le premier chiffre tapé le remplace. Sans cela, un clic
        posait le curseur dans « 0,00 » et les chiffres étaient refusés
        (12-12-2026, retour d'un utilisateur)."""
        super().focusInEvent(event)
        # Pas au retour d'une autre fenêtre ou d'un menu : la saisie en cours
        # reste telle qu'on l'a laissée.
        if event.reason() not in (Qt.ActiveWindowFocusReason,
                                  Qt.PopupFocusReason):
            # Après le clic, qui sans ce délai replacerait le curseur.
            QTimer.singleShot(0, self, self.selectAll)

    def _normalise(self, texte: str) -> str:
        """Le texte tapé, réécrit comme Qt l'attend en français."""
        sep = self.locale().decimalPoint()
        # Une espace entre deux chiffres (« 1 234 ») sépare les milliers :
        # on l'ôte. Qt, lui, n'accepte la sienne qu'à la bonne place, et
        # refuserait « 1 2 » en cours de frappe.
        t = re.sub(r"(?<=\d)\s(?=\d)", "", texte or "")
        if sep == ".":
            return t
        if sep in t:
            return t.replace(".", "")
        if t.count(".") == 1:
            chiffres = re.match(r"\d*", t.split(".", 1)[1]).group()
            if len(chiffres) <= self.decimals():
                return t.replace(".", sep)
        return t.replace(".", "")

    def validate(self, texte, pos):
        # On juge le texte réécrit, mais on laisse dans le champ le texte
        # TEL QUE TAPÉ. Le point était auparavant changé en virgule dès la
        # frappe : dans « 1.234,56 », il devenait la virgule décimale, le
        # « 4 » dépassait les deux décimales et était refusé, et l'on
        # enregistrait 1,23 € (audit du 23/09/2026). Le sens du point ne se
        # décide qu'une fois le montant entier tapé.
        etat = super().validate(self._normalise(texte), pos)[0]
        return etat, texte, pos

    def valueFromText(self, texte):
        return super().valueFromText(self._normalise(texte))


def boutons_enregistrer_annuler() -> QDialogButtonBox:
    """Les deux boutons du bas d'un formulaire : « Enregistrer » (Entrée) et
    « Annuler » (Échap). « OK » ne disait pas ce qu'il faisait (relecture du
    30/09/2026)."""
    btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    btns.button(QDialogButtonBox.Ok).setText("Enregistrer")
    btns.button(QDialogButtonBox.Cancel).setText("Annuler")
    return btns


def demander_montant(parent, titre: str, question: str, valeur: float = 0.0,
                     mini: float = 0.0, maxi: float = 1_000_000.0):
    """Petite boîte « saisissez un montant », équivalent de
    QInputDialog.getDouble mais bâtie sur MontantSpinBox : le point du pavé
    numérique y est accepté comme la virgule. Renvoie (montant, validé)."""
    dlg = QDialog(parent)
    dlg.setWindowTitle(titre)
    dlg.setMinimumWidth(360)
    lay = QVBoxLayout(dlg)
    lay.addWidget(QLabel(question))
    champ = MontantSpinBox()
    champ.setRange(mini, maxi)
    champ.setDecimals(2)
    champ.setSuffix(" €")
    champ.setValue(valeur)
    champ.selectAll()
    lay.addWidget(champ)
    btns = boutons_enregistrer_annuler()
    btns.accepted.connect(dlg.accept)
    btns.rejected.connect(dlg.reject)
    lay.addWidget(btns)
    ok = dlg.exec() == QDialog.Accepted
    return champ.value(), ok


def fenetre_de_saisie(parent, titre: str, question: str, action: str,
                      texte: str = "", choix=None,
                      modifiable: bool = False) -> QInputDialog:
    """Construit, sans l'afficher, la petite fenêtre « tapez un nom » ou
    « choisissez dans la liste » de Qt, avec un bouton qui dit l'action.

    Les raccourcis QInputDialog.getText / getItem montrent « OK », que la
    charte écarte : « OK » ne dit pas ce qui va se passer. Ici, le bouton
    s'appelle « Créer », « Renommer », « Choisir »… (contrôle des textes du
    04/11/2026). `choix` donne la liste ; `modifiable` permet d'y taper un
    nom absent de la liste."""
    dlg = QInputDialog(parent)
    dlg.setWindowTitle(titre)
    dlg.setLabelText(question)
    if choix is not None:
        dlg.setComboBoxItems(list(choix))
        dlg.setComboBoxEditable(modifiable)
    else:
        dlg.setTextValue(texte)
    dlg.setOkButtonText(action)
    dlg.setCancelButtonText("Annuler")
    return dlg


def demander_texte(parent, titre: str, question: str, action: str,
                   texte: str = ""):
    """Demande un texte (un nom). Renvoie (texte tapé, validé)."""
    dlg = fenetre_de_saisie(parent, titre, question, action, texte=texte)
    ok = dlg.exec() == QDialog.Accepted
    return dlg.textValue(), ok


def demander_choix(parent, titre: str, question: str, choix, action: str,
                   modifiable: bool = False):
    """Fait choisir dans une liste. Renvoie (choix, validé)."""
    dlg = fenetre_de_saisie(parent, titre, question, action, choix=choix,
                            modifiable=modifiable)
    ok = dlg.exec() == QDialog.Accepted
    return dlg.textValue(), ok


def boite_de_confirmation(parent, titre: str, question: str, action: str,
                          garder: str = "Annuler", danger: bool = False,
                          action_par_defaut: bool = False):
    """Construit, sans l'afficher, la boîte qui demande confirmation d'une
    action sans retour. Renvoie (boîte, bouton d'action).

    - Le bouton par défaut est `garder` : Entrée, par réflexe, ne supprime
      rien. Échap choisit aussi `garder`.
    - Le bouton d'action dit ce qu'il fait (« Supprimer la règle »), au lieu
      d'un « Oui » qui oblige à relire la question.
    - `danger` : une suppression montre l'icône d'avertissement.
    - `action_par_defaut` : pour une action qui se défait (suppression
      annulable, archivage), l'action reste le bouton par défaut.

    Laissée à Qt, une question mettait « Oui » par défaut (relecture du
    30/09/2026)."""
    boite = QMessageBox(parent)
    boite.setWindowTitle(titre)
    boite.setIcon(QMessageBox.Warning if danger else QMessageBox.Question)
    boite.setTextFormat(Qt.PlainText)
    boite.setText(question)
    bouton_action = boite.addButton(action, QMessageBox.AcceptRole)
    bouton_garder = boite.addButton(garder, QMessageBox.RejectRole)
    boite.setDefaultButton(bouton_action if action_par_defaut
                           else bouton_garder)
    boite.setEscapeButton(bouton_garder)
    return boite, bouton_action


def confirmer(parent, titre: str, question: str, action: str,
              garder: str = "Annuler", danger: bool = False,
              action_par_defaut: bool = False) -> bool:
    """Pose la question (voir boite_de_confirmation). True seulement si
    l'utilisateur a cliqué le bouton d'action."""
    boite, bouton_action = boite_de_confirmation(
        parent, titre, question, action, garder, danger, action_par_defaut)
    boite.exec()
    return boite.clickedButton() is bouton_action


class PeriodBar(QWidget):
    """Barre du haut : « Période : ‹ [année] [mois] › », mode de date et
    archives.

    Le sélecteur de période était une seule liste où les mois se rangeaient
    en retrait sous leur année ; pour atteindre un mois d'une année passée,
    il fallait choisir l'année, puis rouvrir la liste. Il est coupé en deux
    menus courts, encadrés de deux flèches qui reculent ou avancent d'un
    cran à échelle constante (un mois reste un mois, une année une année) —
    le même sélecteur que dans pv-dashboard et Recharges VE.

    La valeur manipulée n'a pas changé (« all », « 2026 », « 2026-09 ») :
    les vues filtrent exactement comme avant.

    Le bouton « Ce mois-ci » ramène au mois en cours en un clic, et trois
    raccourcis font la même chose au clavier : Ctrl+← (précédent), Ctrl+→
    (suivant), Ctrl+Origine (mois en cours).

    `mois_seulement=True` donne la version du rapport mensuel : un rapport
    porte toujours sur UN mois, les menus n'y proposent donc ni « Toutes
    périodes » ni « Toute l'année », et la barre n'a ni mode de date ni case
    d'archives. Mêmes flèches, même bouton, mêmes raccourcis : les deux
    sélecteurs se manient pareil.
    """

    period_changed = Signal(str)
    date_mode_changed = Signal(str)
    archives_toggled = Signal(bool)

    def __init__(self, parent=None, mois_seulement: bool = False):
        super().__init__(parent)
        self.mois_seulement = mois_seulement
        h = QHBoxLayout(self); h.setContentsMargins(8, 4, 8, 4)

        self.lbl_periode = QLabel("Mois :" if mois_seulement else "Période :")
        h.addWidget(self.lbl_periode)

        # Les deux flèches font le geste le plus fréquent — « et le mois
        # d'avant ? » — en un clic, sans ouvrir de liste.
        self.prev_btn = self._fleche("‹", "Période précédente (Ctrl+←)", -1)
        h.addWidget(self.prev_btn)

        self.annee_combo = QComboBox()
        self.annee_combo.setMinimumWidth(120)
        self.annee_combo.setToolTip(
            "Année affichée, ou « Toute la période » pour tout l'historique.")
        self.annee_combo.currentIndexChanged.connect(self._on_annee)
        h.addWidget(self.annee_combo)

        self.mois_combo = QComboBox()
        self.mois_combo.setMinimumWidth(120)
        self.mois_combo.setToolTip(
            "Mois affiché dans l'année choisie, ou l'année entière.")
        self.mois_combo.currentIndexChanged.connect(self._on_mois)
        h.addWidget(self.mois_combo)

        self.next_btn = self._fleche("›", "Période suivante (Ctrl+→)", +1)
        h.addWidget(self.next_btn)

        # Retour au mois en cours en un clic, après être allé voir un mois
        # passé. Grisé quand on y est déjà : il dit alors aussi qu'on regarde
        # bien le mois en cours, et pas de vieux chiffres.
        self.btn_ce_mois = QPushButton("Ce mois-ci")
        self.btn_ce_mois.setToolTip("Revenir au mois en cours (Ctrl+Origine)")
        self.btn_ce_mois.setAutoDefault(False)
        self.btn_ce_mois.clicked.connect(self._aller_au_mois_en_cours)
        h.addWidget(self.btn_ce_mois)

        # Raccourcis clavier, actifs dans toute la fenêtre qui porte la barre.
        # Une zone de saisie garde ses propres Ctrl+← / Ctrl+→ (sauter d'un
        # mot) : Qt lui laisse la priorité quand elle a le curseur.
        self.raccourcis = []
        for touches, action in (("Ctrl+Left", lambda: self._decaler(-1)),
                                ("Ctrl+Right", lambda: self._decaler(+1)),
                                ("Ctrl+Home", self._aller_au_mois_en_cours)):
            sc = QShortcut(QKeySequence(touches), self)
            sc.setContext(Qt.WindowShortcut)
            sc.activated.connect(action)
            self.raccourcis.append(sc)

        h.addSpacing(20)
        lbl_date = QLabel("Date :")
        self.lbl_date = lbl_date
        h.addWidget(lbl_date)
        self.date_mode_combo = QComboBox()
        self.date_mode_combo.addItem("Date d'opération (vision budget)", "operation")
        self.date_mode_combo.addItem("Date de valeur (solde banque réel)", "valeur")
        self.date_mode_combo.setToolTip(
            "Date opération = jour de l'achat, vision budget\n"
            "Date valeur = jour où la banque débite, solde réel du compte"
        )
        # Par défaut : Date de valeur (solde réel du compte).
        self.date_mode_combo.setCurrentIndex(1)
        self.date_mode_combo.currentIndexChanged.connect(self._emit_date_mode)
        h.addWidget(self.date_mode_combo)

        # Case « Voir les archives » : cachée tant que rien n'est archivé,
        # pour ne rien ajouter à l'écran de ceux qui n'archivent pas.
        h.addSpacing(16)
        self.archives_check = QCheckBox("Voir les archives")
        self.archives_check.setToolTip(
            "Réaffiche les opérations mises de côté par l'archivage")
        self.archives_check.setVisible(False)
        self.archives_check.toggled.connect(self.archives_toggled.emit)
        h.addWidget(self.archives_check)

        if mois_seulement:
            # Le rapport mensuel filtre sur la date d'opération et gère les
            # archives lui-même : ces réglages n'ont rien à faire dans sa barre.
            # Signaux coupés : la barre n'est pas encore prête à les recevoir.
            self.date_mode_combo.blockSignals(True)
            self.date_mode_combo.setCurrentIndex(0)
            self.date_mode_combo.blockSignals(False)
            for w in (lbl_date, self.date_mode_combo, self.archives_check):
                w.hide()
            self.archives_check.setEnabled(False)

        h.addStretch()
        # Raisons pour lesquelles l'onglet affiché ignore la période ou la
        # date (None : elles servent). Voir griser().
        self._raison_periode = None
        self._raison_date = None
        self._infobulles = {w: w.toolTip() for w in self._controles_periode()}
        self._infobulles[self.date_mode_combo] = self.date_mode_combo.toolTip()
        self._transactions: list[dict] = []
        self._current = (date.today().strftime("%Y-%m") if mois_seulement
                         else "all")
        self._current_mode = self.current_date_mode()
        # Au tout premier remplissage, on se place sur le mois en cours
        # (s'il porte des opérations), au lieu de « Toute la période ».
        self._first_fill = True
        self._peupler()

    def _fleche(self, signe: str, infobulle: str, sens: int) -> QPushButton:
        """Un des deux boutons de navigation. Grisé quand il n'y a plus rien
        de ce côté : cliquable mais sans effet, il ferait croire à une
        panne."""
        b = QPushButton(signe)
        b.setFixedWidth(26)
        # Dans une fenêtre de dialogue, Entrée ne doit pas « cliquer » la flèche
        b.setAutoDefault(False)
        # Le chevron est un caractère fin : sans mise en gras il se perd à
        # côté des deux menus.
        police = b.font()
        police.setBold(True)
        police.setPointSize(police.pointSize() + 3)
        b.setFont(police)
        b.setToolTip(infobulle)
        b.clicked.connect(lambda: self._decaler(sens))
        return b

    # ── Remplissage ─────────────────────────────────────────────────
    def update_periods(self, transactions: list[dict]):
        """Reçoit les opérations du compte affiché et remet la barre
        d'aplomb. Appelée à chaque rafraîchissement : de nouveaux mois
        peuvent être apparus, ou la période choisie avoir disparu."""
        self._transactions = list(transactions)
        mode = self.current_date_mode()

        if self._first_fill:
            # Le mois en cours est toujours proposé dans le menu, même vide ;
            # mais on n'OUVRE pas dessus s'il ne porte aucune opération, ce
            # qui donnerait un écran vide sans dire pourquoi.
            courant = date.today().strftime("%Y-%m")
            reels = _mois_des_transactions(self._transactions, mode)
            # (Version « mois seulement » : pas de « toutes périodes » où se
            # replier ; le mois en cours, même vide, est une réponse.)
            self._current = (courant if courant in reels or self.mois_seulement
                             else "all")
            # Tant que le compte est vide, ce premier placement n'a pas
            # vraiment eu lieu : on l'attend pour les premières opérations.
            # Sinon, après le premier import, la barre restait sur « Toutes
            # périodes » (constaté le 12/09/2026).
            self._first_fill = not self._transactions
        elif not self._periode_valide(self._current, mode):
            # Changer de mode peut faire disparaître la période choisie
            # (juillet devient août pour un achat carte).
            self._current = (date.today().strftime("%Y-%m")
                             if self.mois_seulement else "all")

        self._peupler()

    def _periode_valide(self, period: str, mode: str) -> bool:
        """La période choisie existe-t-elle encore dans les deux menus ?"""
        if period == "all":
            return True
        annee = annee_de_periode(period)
        if annee not in annees_disponibles(self._transactions, mode):
            return False
        return (len(period) == 4
                or period in mois_disponibles(self._transactions, annee, mode))

    def _peupler(self):
        """Remet les deux menus d'aplomb sur self._current.

        Les signaux sont coupés pendant l'opération : sans cela, remplir un
        menu déclencherait le changement de période qu'on est en train
        d'appliquer."""
        mode = self.current_date_mode()
        for c in (self.annee_combo, self.mois_combo):
            c.blockSignals(True)

        self.annee_combo.clear()
        for a in annees_disponibles(self._transactions, mode):
            if self.mois_seulement and a == "all":
                continue          # un rapport porte sur un mois, pas sur tout
            self.annee_combo.addItem(period_label(a) if a == "all" else a, a)
        annee = annee_de_periode(self._current)
        self.annee_combo.setCurrentIndex(
            self._index_de(self.annee_combo, annee or "all"))

        # Le menu des mois n'a de sens que sous une année : « toutes
        # périodes » est à cheval sur toutes les années.
        self.mois_combo.clear()
        if annee is None:
            self.mois_combo.addItem("Toute l'année", MOIS_TOUS)
        else:
            for m in mois_disponibles(self._transactions, annee, mode):
                if self.mois_seulement and m == MOIS_TOUS:
                    continue      # ni « Toute l'année » dans un rapport mensuel
                self.mois_combo.addItem(
                    "Toute l'année" if m == MOIS_TOUS else nom_mois_fr(m), m)
            cible = self._current if len(self._current) == 7 else MOIS_TOUS
            self.mois_combo.setCurrentIndex(
                self._index_de(self.mois_combo, cible))

        for c in (self.annee_combo, self.mois_combo):
            c.blockSignals(False)
        self._maj_etat()

    @staticmethod
    def _index_de(combo: QComboBox, valeur: str) -> int:
        """Rang de `valeur` dans un menu, 0 si elle n'y est pas."""
        return next((i for i in range(combo.count())
                     if combo.itemData(i) == valeur), 0)

    def _controles_periode(self):
        return (self.lbl_periode, self.prev_btn, self.annee_combo,
                self.mois_combo, self.next_btn, self.btn_ce_mois)

    def griser(self, raison_periode=None, raison_date=None):
        """Grise la période et/ou le choix de la date quand l'onglet affiché
        n'en tient pas compte, avec une infobulle qui dit pourquoi (charte :
        sans cela, on croit voir les chiffres de la période choisie).
        Appelée à chaque changement d'onglet ; None remet en service."""
        self._raison_periode = raison_periode
        self._raison_date = raison_date
        for w in self._controles_periode():
            w.setToolTip(raison_periode or self._infobulles[w])
        self.lbl_date.setEnabled(raison_date is None)
        self.date_mode_combo.setEnabled(raison_date is None)
        self.date_mode_combo.setToolTip(
            raison_date or self._infobulles[self.date_mode_combo])
        self._maj_etat()

    def _maj_etat(self):
        """Active ou grise le menu des mois, les deux flèches et le bouton
        « Ce mois-ci » (tous grisés si l'onglet ignore la période)."""
        actif = self._raison_periode is None
        self.lbl_periode.setEnabled(actif)
        self.annee_combo.setEnabled(actif)
        if not actif:
            for w in (self.mois_combo, self.prev_btn, self.next_btn, self.btn_ce_mois):
                w.setEnabled(False)
            return
        mode = self.current_date_mode()
        self.mois_combo.setEnabled(annee_de_periode(self._current) is not None)
        for bouton, sens in ((self.prev_btn, -1), (self.next_btn, +1)):
            bouton.setEnabled(periode_voisine(
                self._transactions, self._current, sens, mode) is not None)
        self.btn_ce_mois.setEnabled(
            self._current != date.today().strftime("%Y-%m"))

    # ── Changements de période ──────────────────────────────────────
    def _appliquer(self, period: str):
        """Change la période affichée, remet la barre d'aplomb et prévient la
        fenêtre principale."""
        period = period or "all"
        if period == self._current:
            return
        self._current = period
        self._peupler()
        self.period_changed.emit(period)

    def _on_annee(self, idx: int):
        valeur = self.annee_combo.itemData(idx)
        if valeur is None:
            return
        # En changeant d'année on garde le mois affiché s'il existe là-bas :
        # c'est ce qu'on veut pour comparer un mois d'une année sur l'autre.
        # Sinon on montre l'année entière plutôt qu'un écran vide — ou, dans
        # la version « mois seulement », le mois le plus récent de l'année.
        if valeur != "all" and len(self._current) == 7:
            dispo = mois_disponibles(self._transactions, valeur,
                                     self.current_date_mode())
            candidat = f"{valeur}-{self._current[5:7]}"
            if candidat in dispo:
                valeur = candidat
            elif self.mois_seulement:
                valeur = next((m for m in dispo if m != MOIS_TOUS), valeur)
        self._appliquer(valeur)

    def _on_mois(self, idx: int):
        valeur = self.mois_combo.itemData(idx)
        if valeur is None:
            return
        if valeur == MOIS_TOUS:
            valeur = self.annee_combo.currentData() or "all"
        self._appliquer(valeur)

    def _decaler(self, sens: int):
        """Un cran en arrière (sens=-1) ou en avant (+1), à échelle constante :
        un mois reste un mois, une année reste une année."""
        if self._raison_periode:        # grisée : les raccourcis aussi
            return
        voisine = periode_voisine(self._transactions, self._current, sens,
                                  self.current_date_mode())
        if voisine is not None:
            self._appliquer(voisine)

    def _aller_au_mois_en_cours(self):
        """Bouton « Ce mois-ci » et Ctrl+Origine. Le mois en cours figure
        toujours dans les menus, même sans opération."""
        if self._raison_periode:
            return
        self._appliquer(date.today().strftime("%Y-%m"))

    def choisir_periode(self, period: str):
        """Place la barre sur une période donnée de l'extérieur (le rapport
        mensuel s'ouvre sur la période de la fenêtre principale)."""
        self._appliquer(period)

    # ── Le reste de la barre ────────────────────────────────────────
    def _emit_date_mode(self):
        m = self.date_mode_combo.currentData() or "operation"
        if m != self._current_mode:
            self._current_mode = m
            self.date_mode_changed.emit(m)

    def set_archives_disponibles(self, nb: int):
        """Montre la case « Voir les archives » seulement s'il y a quelque
        chose à voir, et rappelle combien."""
        if self.mois_seulement:
            return                # pas de case d'archives dans cette version
        self.archives_check.setVisible(bool(nb))
        if nb:
            self.archives_check.setText(f"Voir les archives ({nb})")
        if not nb and self.archives_check.isChecked():
            self.archives_check.setChecked(False)

    def garder_si_possible(self, transactions: list[dict]):
        """Changement de compte (03-12-2026) : la période affichée reste si
        elle existe aussi dans le nouveau compte (comparer juin sur deux
        comptes sans le rechoisir) ; sinon, retour au placement de départ."""
        avant = self._transactions
        self._transactions = list(transactions)
        valide = self._periode_valide(self._current, self.current_date_mode())
        self._transactions = avant
        if not valide:
            self.reset_selection()

    def reset_selection(self):
        """Repart du mois en cours au prochain remplissage. Sert quand on
        change de compte : les périodes disponibles ne sont plus les mêmes."""
        self._first_fill = True

    def current_period(self) -> str:
        return self._current

    def current_date_mode(self) -> str:
        return self.date_mode_combo.currentData() or "operation"
