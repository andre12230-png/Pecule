"""Dialogues d'édition (transaction, comptes, réglages, règle, récurrence)."""

import sqlite3
from typing import Optional

from PySide6.QtCore import Qt, QDate, QEvent, QObject
from PySide6.QtGui import QColor, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QLineEdit, QComboBox, QDialog, QFormLayout, QDateEdit, QCheckBox,
    QDialogButtonBox, QFrame, QRadioButton, QSpinBox, QCompleter, QMessageBox,
    QListWidget, QListWidgetItem, QPushButton, QScrollArea,
    QButtonGroup,
)
from shiboken6 import isValid

from ..constants import (
    CATEGORIES_DEFAUT, CATEGORIES_NON_MASQUABLES, TYPES_OPERATION, FREQUENCIES,
    type_affiche,
)
from ..utils import (
    fmt_euro, fmt_date_fr, carte_a_debit_differe, regle_debit_differe,
    numero_cheque, alerte_sens_saisie, deaccent,
)
from ..rules import regle_qui_s_applique, texte_des_regles
from ..database import date_depart_par_defaut
from ..accords import accorde, nombre, pluriel
from ..erreurs import erreur_en_clair
from ..labels import build_libelle_profiles
from ..theme import T, TAILLE_NORMALE, TAILLES
from .case_note import CaseNote
from .widgets import (
    MontantSpinBox, boutons_enregistrer_annuler, confirmer, demander_montant,
    demander_texte,
)

# Messages de saisie incomplète : ce qui manque, puis comment faire.
LIBELLE_MANQUANT = ("Indiquez un libellé : le nom de l'opération, tel qu'il "
                    "figure sur le relevé (par exemple « Boulangerie »).")
MONTANT_MANQUANT = ("Indiquez un montant supérieur à zéro. Le sens — débit "
                    "ou crédit — se choisit juste au-dessus.")
LIBELLE_RECURRENCE_MANQUANT = ("Indiquez un libellé : le nom de l'opération "
                               "récurrente (par exemple « Loyer »).")
BOUTON_EXPORTER = "📤 Exporter vers une autre installation…"
BOUTON_FUSIONNER = "♻️ Fusionner un export…"
MOTIF_TROP_COURT = ("Le motif doit faire au moins 2 caractères : c'est le mot "
                    "que le libellé doit contenir (par exemple « carrefour »).")
CATEGORIE_MANQUANTE = ("Choisissez la catégorie que la règle donnera aux "
                       "opérations reconnues (par exemple « Alimentation »).")


def calendrier_lisible(case: QDateEdit) -> None:
    """Samedis et dimanches du calendrier d'une case de date dans le rouge
    des dépenses du thème. Qt les écrit en rouge vif, pur : 4,0 pour 1
    sur le blanc, 3,7 sur le fond sombre, sous les 4,5 de la charte
    (relecture du mode sombre, 14/10/2026)."""
    calendrier = case.calendarWidget()
    for jour in (Qt.Saturday, Qt.Sunday):
        forme = calendrier.weekdayTextFormat(jour)
        forme.setForeground(QColor(T["debit"]))
        calendrier.setWeekdayTextFormat(jour, forme)


# « Aucune date de fin » : la case garde la plus petite date permise, et
# l'affiche en « (aucune) ».
SANS_DATE_DE_FIN = QDate(1900, 1, 1)


class _CalendrierSurAujourdhui(QObject):
    """Quand le calendrier d'une case vide s'ouvre, l'amène sur le mois en
    cours. Sans cela, il s'ouvrait en janvier 1900, la date qui veut dire
    « aucune » : il fallait remonter plus de cent vingt ans (signalé par un
    utilisateur le 04/12/2026). On change seulement le mois montré : la
    date de la case reste « (aucune) » tant qu'on ne clique pas un jour."""

    def __init__(self, case: QDateEdit):
        super().__init__(case)
        self.case = case

    def eventFilter(self, objet, evenement):
        if (evenement.type() == QEvent.Show
                and self.case.date() == self.case.minimumDate()):
            aujourd_hui = QDate.currentDate()
            objet.setCurrentPage(aujourd_hui.year(), aujourd_hui.month())
        return False


def case_date_de_fin() -> QDateEdit:
    """Case « Date de fin » d'une récurrence : « (aucune) » au départ, et un
    calendrier qui s'ouvre sur le mois en cours tant qu'elle est vide."""
    case = QDateEdit()
    case.setCalendarPopup(True)
    calendrier_lisible(case)
    case.setDisplayFormat("dd/MM/yyyy")
    case.setSpecialValueText("(aucune)")
    case.setMinimumDate(SANS_DATE_DE_FIN)
    case.setDate(SANS_DATE_DE_FIN)
    case.calendarWidget().installEventFilter(_CalendrierSurAujourdhui(case))
    return case


def garder_la_frappe(combo: QComboBox):
    """Garde dans une liste modifiable le nom tapé, avec ses majuscules et
    minuscules à lui.

    Qt cherche les noms connus sans tenir compte de la casse : taper
    « Alimentation » puis Entrée redonnait « ALIMENTATION » s'il était déjà
    dans la liste (catégories en capitales venues d'un import QIF). Il était
    alors impossible de corriger l'écriture (signalé le 13/10/2026).

    On retient donc la dernière frappe ; si Qt la remplace par le même mot
    écrit autrement, on remet la frappe. Un début de mot complété par la
    case (« alim » → « ALIMENTATION ») n'est pas touché : ce n'est pas le
    même mot."""
    edition = combo.lineEdit()
    frappe = {"texte": ""}

    def noter(texte: str):
        frappe["texte"] = texte

    def retablir(texte: str):
        # Quand la fenêtre est détruite, Qt signale un dernier changement de
        # texte alors que la case n'existe plus : rien à rétablir.
        if not isValid(combo):
            return
        # La case est relue à chaque fois, et non gardée depuis le départ :
        # PySide peut déclarer « morte » une référence ancienne alors que la
        # case existe toujours (vu le 17-12-2026 avec l'habillage moderne :
        # la frappe n'était plus rétablie).
        case = combo.lineEdit()
        if case is None or not isValid(case):
            return
        # On compare avec la frappe NON rognée : une espace tapée en fin de
        # mot (« Petits ») doit rester, sinon elle est effacée aussitôt.
        tape = frappe["texte"]
        mot = tape.strip()
        if mot and texte != tape and texte.strip().casefold() == mot.casefold():
            case.setText(tape)

    edition.textEdited.connect(noter)       # seulement ce que tape la personne
    edition.textChanged.connect(retablir)   # tout changement, Qt compris


def sous_categories_connues(transactions: list[dict]):
    """Les sous-catégories déjà employées : { catégorie: [sous-catégories] },
    puis la liste de toutes, pour une catégorie qui n'en a encore aucune.
    Servent aux listes « Sous-catégorie » des deux fenêtres de saisie."""
    par_cat: dict[str, list[str]] = {}
    for t in transactions:
        c = (t.get("categorie") or "").strip()
        sc = (t.get("sous_cat") or "").strip()
        if c and sc:
            par_cat.setdefault(c, [])
            if sc not in par_cat[c]:
                par_cat[c].append(sc)
    toutes = sorted({sc for lst in par_cat.values() for sc in lst})
    return par_cat, toutes


class SaisieProtegee:
    """Pour une fenêtre de saisie : ce qui est tapé ne se perd pas sans un
    mot (charte ; choix de l'auteur du 08/10/2026). Les valeurs sont
    mémorisées en fin de construction (_photographier_saisie) ; fermer sans
    enregistrer (Annuler, Échap, la croix) alors qu'elles ont changé demande
    « Fermer sans enregistrer » ou « Continuer la saisie », ce dernier par
    défaut."""

    def _etat_saisie(self):
        try:
            return self.values()
        except Exception:
            return None

    def _photographier_saisie(self):
        self._saisie_initiale = self._etat_saisie()

    # Écriture confiée par l'appelant (audit du 04-11-2026, T05) : une
    # fonction qui reçoit values() et enregistre. Elle est appelée AVANT la
    # fermeture : si elle échoue, la fenêtre reste ouverte avec la saisie,
    # et l'on peut réessayer. Avant, la fenêtre se fermait d'abord et une
    # écriture en échec (base occupée, disque plein) perdait tout.
    enregistreur = None

    def accept(self):
        if self.enregistreur is not None:
            try:
                self.enregistreur(self.values())
            except (sqlite3.Error, OSError) as e:
                QMessageBox.warning(
                    self, "Opération non enregistrée",
                    f"{erreur_en_clair(e)}\n\nRien n'a été enregistré. Votre "
                    "saisie est gardée dans cette fenêtre : vous pouvez "
                    "réessayer.")
                return
        QDialog.accept(self)

    def reject(self):
        initiale = getattr(self, "_saisie_initiale", None)
        if initiale is not None and self._etat_saisie() != initiale:
            if not confirmer(
                    self, "Saisie non enregistrée",
                    "Les valeurs tapées dans cette fenêtre ne sont pas "
                    "enregistrées. Fermer quand même ? Elles seront perdues.",
                    action="Fermer sans enregistrer",
                    garder="Continuer la saisie"):
                return
        QDialog.reject(self)


def signaler_cote_protege(parent, etat: str) -> None:
    """Après modifier_avec_liee : dit que l'autre côté n'a pas suivi."""
    if etat == "protegee":
        QMessageBox.information(
            parent, "Autre côté du virement inchangé",
            "L'autre côté de ce virement est déjà pointé : il correspond au "
            "relevé de son compte et n'a pas été changé. Si les deux doivent "
            "s'accorder, corrigez-le sur ce compte-là.")


def message_parts_ajustees(avant: list[dict], apres: list[dict]) -> str:
    """Ce que le nouveau montant a fait aux parts d'une opération ventilée
    (voir Database._ajuster_parts) ; "" si rien n'a changé."""
    if not avant:
        return ""
    if not apres:
        return ("Avec ce montant, l'opération ne peut plus être partagée "
                "entre plusieurs catégories : sa ventilation est retirée. "
                "Elle reprend sa propre catégorie.")
    lignes = []
    for p, q in zip(avant, apres):
        if round(p["montant"] * 100) != round(q["montant"] * 100):
            nom = p["categorie"] + (f" — {p['sous_cat']}" if p.get("sous_cat") else "")
            lignes.append(f"• {nom} : {fmt_euro(p['montant'])} → "
                          f"{fmt_euro(q['montant'])}")
    if not lignes:
        return ""
    return ("Le montant a changé : les parts de la ventilation ont suivi.\n\n"
            + "\n".join(lignes)
            + "\n\nPour les répartir autrement : clic droit › Ventiler…")


def signaler_parts_ajustees(parent, avant: list[dict], apres: list[dict]) -> None:
    """Après une modification : dit comment les parts ont suivi le montant."""
    texte = message_parts_ajustees(avant, apres)
    if texte:
        QMessageBox.information(parent, "Ventilation ajustée", texte)


class VirementDialog(SaisieProtegee, QDialog):
    """Virement de compte à compte : un seul formulaire, deux opérations."""

    def __init__(self, parent, comptes: list, compte_actuel: str):
        super().__init__(parent)
        self.setWindowTitle("Virement entre deux comptes")
        self.setMinimumWidth(420)
        layout = QFormLayout(self)

        self.de = QComboBox()
        self.vers = QComboBox()
        for c in comptes:
            self.de.addItem(c["nom"], c["id"])
            self.vers.addItem(c["nom"], c["id"])
        self.de.setCurrentIndex(max(0, self.de.findData(compte_actuel)))
        self.vers.setCurrentIndex(
            next((i for i in range(self.vers.count())
                  if self.vers.itemData(i) != compte_actuel), 0))
        layout.addRow("Depuis le compte :", self.de)
        layout.addRow("Vers le compte :", self.vers)

        self.date = QDateEdit()
        self.date.setCalendarPopup(True)
        calendrier_lisible(self.date)
        self.date.setDisplayFormat("dd/MM/yyyy")
        self.date.setDate(QDate.currentDate())
        layout.addRow("Date :", self.date)

        self.montant = MontantSpinBox()
        self.montant.setRange(0.0, 1_000_000.0)
        self.montant.setDecimals(2)
        self.montant.setSuffix(" €")
        self.montant.setSingleStep(1.0)
        layout.addRow("Montant :", self.montant)

        # Case Note avec correcteur d'orthographe (05-11-2026) : les noms des
        # comptes ne sont pas soulignés.
        self.note = CaseNote()
        self.note.setMaxLength(200)
        self.note.ajouter_mots_connus(c["nom"] for c in comptes)
        layout.addRow("Note :", self.note)

        explication = QLabel(
            "Pécule crée la sortie et l'entrée, classées « Virements "
            "internes ». Elles restent ⏳ prévues jusqu'à l'import du relevé "
            "de chaque compte, qui les complète sans doublon. Ce virement "
            "s'enregistre dans Pécule seulement : il ne passe aucun ordre à "
            "votre banque.")
        explication.setWordWrap(True)
        explication.setStyleSheet(f"color:{T['texte_discret']}; font-size:9pt")
        layout.addRow(explication)

        btns = boutons_enregistrer_annuler()
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)
        self._photographier_saisie()

    def values(self) -> dict:
        return {"de": self.de.currentData(), "vers": self.vers.currentData(),
                "date": self.date.date().toString("yyyy-MM-dd"),
                "montant": self.montant.value(),
                "note": self.note.text().strip()}

    def accept(self):
        if self.de.currentData() == self.vers.currentData():
            QMessageBox.warning(self, "Comptes identiques",
                                "Choisissez deux comptes différents : celui "
                                "d'où part l'argent et celui où il arrive.")
            return
        if self.montant.value() < 0.005:
            QMessageBox.warning(self, "Montant manquant",
                                "Indiquez le montant du virement, supérieur "
                                "à zéro.")
            return
        super().accept()


class TxDialog(SaisieProtegee, QDialog):
    """Boîte de dialogue d'ajout / modification d'opération."""

    def __init__(self, parent=None, tx: Optional[dict] = None,
                 categories: list[str] = None,
                 all_transactions: list[dict] = None,
                 modele: Optional[dict] = None,
                 date_proposee: Optional[str] = None,
                 regles: Optional[list] = None):
        """`modele` (05/11/2026, « Dupliquer… ») : une opération existante
        dont la NOUVELLE opération reprend date, montant, libellé, type,
        catégorie et note. Ni le pointage, ni le numéro de chèque, ni la
        référence bancaire ne sont recopiés : la copie n'a pas encore été
        vérifiée sur le relevé. Ignoré si `tx` est donné (modification).

        `date_proposee` (03-12-2026) : date ISO de départ d'une nouvelle
        opération vide, à la place de la date du jour. « Enregistrer et
        nouvelle » y met la date de l'opération qu'on vient d'enregistrer :
        on saisit souvent un relevé passé, ligne après ligne.

        `regles` (16-12-2026) : les règles auto. Quand un libellé connu est
        choisi dans la liste, la règle qui le classe passe avant
        l'historique pour la catégorie et la sous-catégorie proposées."""
        super().__init__(parent)
        self.setWindowTitle("Modifier l'opération" if tx else "Nouvelle opération")
        self.tx = tx
        self.all_tx = all_transactions or []
        self._regles = [dict(r) for r in (regles or [])]
        self.setMinimumWidth(480)

        layout = QFormLayout(self)

        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        calendrier_lisible(self.date_edit)
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        layout.addRow("Date :", self.date_edit)

        self.date_val = QDateEdit()
        self.date_val.setCalendarPopup(True)
        calendrier_lisible(self.date_val)
        self.date_val.setDisplayFormat("dd/MM/yyyy")
        layout.addRow("Date valeur :", self.date_val)

        # Rappel affiché seulement pour les achats par carte (débit différé)
        self.dv_hint = QLabel(
            "💳 Carte à débit différé : date de valeur proposée d'après vos "
            "achats carte précédents (à défaut, le 4 du mois suivant) — "
            "corrigez-la si besoin. L'opération ne comptera dans le solde "
            "qu'à cette date.")
        self.dv_hint.setWordWrap(True)
        self.dv_hint.setStyleSheet(f"color:{T['avertissement']}; font-size:9pt")
        self.dv_hint.setVisible(False)
        layout.addRow("", self.dv_hint)

        sens_row = QHBoxLayout()
        self.rb_debit = QRadioButton("Débit (sortie)")
        self.rb_credit = QRadioButton("Crédit (entrée)")
        self.rb_debit.setChecked(True)
        sens_row.addWidget(self.rb_debit)
        sens_row.addWidget(self.rb_credit)
        sens_row.addStretch()
        sens_wrap = QWidget(); sens_wrap.setLayout(sens_row)
        layout.addRow("Sens :", sens_wrap)

        self.montant = MontantSpinBox()
        self.montant.setRange(0.0, 1_000_000.0)
        self.montant.setDecimals(2)
        self.montant.setSuffix(" €")
        self.montant.setSingleStep(1.0)
        layout.addRow("Montant :", self.montant)

        self.libelle = QLineEdit()
        self.libelle.setMaxLength(120)
        # Autocomplétion : propose les libellés déjà enregistrés.
        # Tri par fréquence décroissante puis alphabétique, recherche
        # insensible à la casse et par sous-chaîne (« contient »).
        lib_counts: dict[str, int] = {}
        for t in self.all_tx:
            lbl = (t.get("libelle") or "").strip()
            if lbl:
                lib_counts[lbl] = lib_counts.get(lbl, 0) + 1
        libelles = sorted(lib_counts, key=lambda l: (-lib_counts[l], l.lower()))
        self._lib_completer = QCompleter(libelles, self)
        self._lib_completer.setCaseSensitivity(Qt.CaseInsensitive)
        self._lib_completer.setFilterMode(Qt.MatchContains)
        self._lib_completer.setCompletionMode(QCompleter.PopupCompletion)
        self._lib_completer.setMaxVisibleItems(12)
        # Nom de la liste, pour l'habillage commun (ui/habillage.py) : elle
        # s'ouvre hors de la fenêtre et ne recevait aucune règle.
        self._lib_completer.popup().setObjectName("listeSuggestion")
        self.libelle.setCompleter(self._lib_completer)
        # Pré-remplissage intelligent : profil habituel par libellé
        self._lib_profiles = build_libelle_profiles(self.all_tx)
        self._lib_completer.activated[str].connect(self._apply_libelle_profile)
        layout.addRow("Libellé :", self.libelle)

        self.type_combo = QComboBox()
        # Le type s'affiche accentué ; la valeur enregistrée (sans accents)
        # voyage dans la donnée de chaque ligne de la liste.
        for typ in TYPES_OPERATION:
            self.type_combo.addItem(type_affiche(typ), typ)
        layout.addRow("Type :", self.type_combo)

        self.cat = QComboBox()
        self.cat.setEditable(True)
        garder_la_frappe(self.cat)
        # La liste reçue vient de `db.categories_proposees()` : elle tient
        # déjà compte des catégories que l'utilisateur a masquées. On n'y
        # rajoute donc plus les 17 d'origine, sans quoi le masquage n'aurait
        # aucun effet ici.
        all_cats = sorted(set(categories)) if categories else sorted(CATEGORIES_DEFAUT)
        self.cat.addItems(all_cats)
        # Case vide au départ : elle proposait la première de la liste
        # (« Abonnements »), et une saisie validée sans y toucher était
        # classée là sans raison (relecture de design du 01/10/2026). Une
        # modification rouvre, plus bas, sur la catégorie enregistrée.
        self.cat.setCurrentIndex(-1)
        # Le champ est libre : rien ne le disait, et les 17 catégories
        # livrées avaient l'air imposées.
        self.cat.setToolTip(
            "Choisissez dans la liste, ou tapez le nom d'une catégorie à "
            "vous (« Animaux », « Vacances »…) : elle sera créée et "
            "proposée ensuite partout, budget compris.")
        layout.addRow("Catégorie :", self.cat)

        # Sous-catégorie : combobox éditable avec autocomplétion
        # filtrée par la catégorie sélectionnée
        self.sous_cat = QComboBox()
        self.sous_cat.setEditable(True)
        garder_la_frappe(self.sous_cat)
        self.sous_cat.lineEdit().setMaxLength(80)
        self.sous_cat.setInsertPolicy(QComboBox.NoInsert)  # pas d'ajout auto à la liste
        self._subcat_by_cat, self._all_subcats = sous_categories_connues(self.all_tx)
        layout.addRow("Sous-catégorie :", self.sous_cat)

        # Mettre à jour la liste à chaque changement de catégorie
        self.cat.currentTextChanged.connect(self._update_subcat_list)
        self._update_subcat_list(self.cat.currentText())

        # Case Note avec correcteur d'orthographe (05-11-2026) : les mots déjà
        # présents dans les libellés, catégories et sous-catégories (noms de
        # magasins, de villes...) ne sont pas soulignés.
        self.note = CaseNote()
        self.note.setMaxLength(200)
        self.note.ajouter_mots_connus(
            [t.get("libelle") or "" for t in self.all_tx]
            + [t.get("libelle_op") or "" for t in self.all_tx]
            + all_cats + self._all_subcats)
        layout.addRow("Note :", self.note)

        # N° de chèque : n'apparaît que pour le type « Cheque ». Il est rangé
        # dans la colonne « reference » de l'opération — celle où l'import QIF
        # met déjà le numéro —, donc sans rien changer à la base.
        self.cheque_lbl = QLabel("N° de chèque :")
        self.num_cheque = QLineEdit()
        self.num_cheque.setMaxLength(20)
        self.num_cheque.setPlaceholderText("ex. 1234567")
        layout.addRow(self.cheque_lbl, self.num_cheque)

        self.pointee = QCheckBox("Pointée — vérifiée sur le relevé bancaire")
        layout.addRow("", self.pointee)

        # Saisie d'avance : l'opération est attendue mais n'a pas encore paru
        # sur le relevé. À l'import, la ligne réelle viendra la compléter (même
        # si la banque la passe un autre jour) au lieu de faire doublon.
        self.prevue = QCheckBox(
            "⏳ Échéance prévue — pas encore passée en banque")
        self.prevue.setToolTip(
            "À cocher pour une opération saisie d'avance (prélèvement attendu, "
            "virement annoncé…).\nÀ l'import du relevé, elle sera complétée "
            "avec la date et le montant réels au lieu d'être doublonnée.")
        layout.addRow("", self.prevue)
        if tx and tx.get("virement_lie"):
            lien = QLabel("🔁 Virement entre deux comptes : un changement de "
                          "date ou de montant suit sur l'autre compte, sauf "
                          "si l'opération y est déjà pointée.")
            lien.setWordWrap(True)
            lien.setStyleSheet(f"color:{T['texte_discret']}; font-size:9pt")
            layout.addRow("", lien)
        # Une opération confirmée par la banque n'est plus une prévision.
        self.pointee.toggled.connect(
            lambda coche: (self.prevue.setChecked(False) if coche else None,
                           self.prevue.setEnabled(not coche)))

        # ── Section « Mémoriser » (création de règle inline) ──────────
        sep = QFrame(); sep.setFrameShape(QFrame.HLine); sep.setStyleSheet(f"color:{T['filet']}")
        layout.addRow(sep)

        self.create_rule = QCheckBox("🧠 Mémoriser : créer une règle de catégorisation à partir de cette opération")
        layout.addRow("", self.create_rule)

        # Bloc qui apparaît quand « Mémoriser » est coché
        self.rule_pattern_lbl = QLabel("Motif :")
        self.rule_pattern = QLineEdit()
        self.rule_pattern.setPlaceholderText("Texte qui doit figurer dans le libellé (laissé vide : le libellé entier)")
        self.rule_match_info = QLabel("")
        self.rule_match_info.setStyleSheet(f"color:{T['texte_discret']}; font-size:10pt")

        self.rule_use_amount = QCheckBox("🎯 Affiner par montant — ne s'applique qu'à ce montant exact")
        self.rule_no_overwrite = QCheckBox("🔒 Ne pas écraser les catégories déjà saisies")

        # Rangées (cachées par défaut)
        self._rule_rows = []
        for lbl, w in [
            (self.rule_pattern_lbl, self.rule_pattern),
            (QLabel(""), self.rule_match_info),
            (QLabel(""), self.rule_use_amount),
            (QLabel(""), self.rule_no_overwrite),
        ]:
            layout.addRow(lbl, w)
            self._rule_rows.append((lbl, w))
        self._set_rule_rows_visible(False)

        # Câblage
        self.create_rule.toggled.connect(self._on_create_rule_toggled)
        self.rule_pattern.textChanged.connect(self._update_match_info)
        self.rule_use_amount.toggled.connect(self._update_match_info)
        self.montant.valueChanged.connect(self._update_match_info)
        self.rb_credit.toggled.connect(self._update_match_info)
        self.libelle.textChanged.connect(self._maybe_update_pattern_default)
        self._pattern_user_edited = False
        self.rule_pattern.textEdited.connect(lambda _: setattr(self, "_pattern_user_edited", True))

        # ── Section « Opération récurrente » ─────────────────────────
        sep2 = QFrame(); sep2.setFrameShape(QFrame.HLine); sep2.setStyleSheet(f"color:{T['filet']}")
        layout.addRow(sep2)

        self.create_recurring = QCheckBox(
            "🔮 Opération récurrente : générer automatiquement les prochaines occurrences")
        layout.addRow("", self.create_recurring)

        self.rec_freq_lbl = QLabel("Fréquence :")
        self.rec_freq = QComboBox()
        for code, label in FREQUENCIES:
            self.rec_freq.addItem(label, code)
        # Mensuelle par défaut
        idx_m = self.rec_freq.findData("monthly")
        if idx_m >= 0:
            self.rec_freq.setCurrentIndex(idx_m)

        self.rec_day_lbl = QLabel("Jour du mois :")
        self.rec_day = QSpinBox()
        self.rec_day.setRange(1, 31); self.rec_day.setValue(1)

        self.rec_end_lbl = QLabel("Date de fin :")
        self.rec_end = case_date_de_fin()

        self._rec_rows = []
        for lbl, w in [
            (self.rec_freq_lbl, self.rec_freq),
            (self.rec_day_lbl, self.rec_day),
            (self.rec_end_lbl, self.rec_end),
        ]:
            layout.addRow(lbl, w)
            self._rec_rows.append((lbl, w))
        self._set_rec_rows_visible(False)
        self.create_recurring.toggled.connect(self._on_create_rec_toggled)

        self.btns = boutons_enregistrer_annuler()
        self.btns.accepted.connect(self._validate_and_accept)
        self.btns.rejected.connect(self.reject)

        # « Enregistrer et nouvelle » : enregistre, puis rouvre une fenêtre
        # vide pour l'opération suivante. Seulement à la création — modifier
        # une opération n'enchaîne rien. Demandé par un utilisateur qui saisit
        # plusieurs opérations à la suite (questionnaire « Votre avis »,
        # 24/09/2026). L'appelant lit `enchainer` après la fermeture.
        self.enchainer = False
        self.b_encore = None
        if tx is None:
            self.b_encore = self.btns.addButton(
                "Enregistrer et nouvelle", QDialogButtonBox.ApplyRole)
            self.b_encore.setToolTip(
                "Enregistre cette opération et rouvre aussitôt une fenêtre "
                "vide pour la suivante.\nRaccourci : Ctrl+Entrée.")
            self.b_encore.clicked.connect(self._enregistrer_et_continuer)
            QShortcut(QKeySequence("Ctrl+Return"), self,
                      activated=self._enregistrer_et_continuer)

        layout.addRow(self.btns)

        # Pré-remplissage : l'opération modifiée, ou le modèle d'une copie
        source = tx or modele
        if source:
            d = QDate.fromString(source["date"], "yyyy-MM-dd")
            self.date_edit.setDate(d)
            dv = source.get("date_valeur") or source["date"]
            self.date_val.setDate(QDate.fromString(dv, "yyyy-MM-dd"))
            self.montant.setValue(abs(source.get("montant", 0)))
            if source.get("montant", 0) >= 0:
                self.rb_credit.setChecked(True)
            self.libelle.setText(source.get("libelle", ""))
            idx = self.type_combo.findData(source.get("type", ""))
            if idx >= 0:
                self.type_combo.setCurrentIndex(idx)
            self.cat.setCurrentText(source.get("categorie", ""))
            self.sous_cat.setCurrentText(source.get("sous_cat", ""))
            self.note.setText(source.get("info", ""))
        if tx:
            self.num_cheque.setText(numero_cheque(tx))
            self.pointee.setChecked(bool(tx.get("pointee")))
            self.prevue.setChecked(bool(tx.get("prevue"))
                                   and not tx.get("pointee"))
        elif not modele:
            depart = QDate.currentDate()
            if date_proposee:
                proposee = QDate.fromString(date_proposee[:10], "yyyy-MM-dd")
                if proposee.isValid():
                    depart = proposee
            self.date_edit.setDate(depart)
            self.date_val.setDate(depart)

        # ── Date de valeur automatique (carte à débit différé) ────────
        # Branché APRÈS le pré-remplissage pour ne pas écraser les valeurs
        # d'une opération existante. Sur une opération déjà enregistrée, la
        # date de valeur est considérée comme fixée : on n'y touche plus.
        self._dv_user_edited = bool(tx)
        self._dv_updating = False
        self.date_val.dateChanged.connect(self._on_date_val_changed)
        self.date_edit.dateChanged.connect(lambda _d: self._sync_date_valeur())
        # Le type et le sens décident de la règle : leur changement RELANCE le
        # calcul, même sur une opération déjà enregistrée (cf. _on_nature_changed).
        self.type_combo.currentTextChanged.connect(lambda _t: self._on_nature_changed())
        self.rb_debit.toggled.connect(lambda _c: self._on_nature_changed())
        self._sync_date_valeur()

        # Le champ « N° de chèque » suit le type choisi.
        self.type_combo.currentTextChanged.connect(
            lambda _t: self._maj_champ_cheque())
        self._maj_champ_cheque()

        # Initialisation du motif par défaut = libellé
        self.rule_pattern.setText(self.libelle.text())
        self._photographier_saisie()

    def _est_un_cheque(self) -> bool:
        return self.type_combo.currentData() == "Cheque"

    def _maj_champ_cheque(self):
        """Montre le champ « N° de chèque » pour un chèque, le cache sinon."""
        visible = self._est_un_cheque()
        if visible != self.num_cheque.isVisibleTo(self):
            self.cheque_lbl.setVisible(visible)
            self.num_cheque.setVisible(visible)
            self.adjustSize()

    def _on_date_val_changed(self, _d):
        """L'utilisateur a saisi lui-même une date de valeur : on arrête de
        la recalculer automatiquement (sa saisie fait foi)."""
        if not self._dv_updating:
            self._dv_user_edited = True

    def _on_nature_changed(self):
        """Le TYPE ou le SENS de l'opération vient de changer : l'ancienne
        date de valeur découlait du choix précédent, elle est donc recalculée
        — y compris sur une opération déjà enregistrée.

        Piège vécu : un prélèvement saisi d'abord en « Carte bancaire » avait
        reçu la date du 4 du mois suivant ; corriger le type ensuite ne
        remettait pas la date de valeur au jour du prélèvement, et l'opération
        restait hors du solde bancaire réel."""
        self._dv_user_edited = False
        self._sync_date_valeur()

    def _compte_en_debit_differe(self) -> bool:
        """Ce compte a-t-il une carte à débit différé ?

        Beaucoup de cartes sont à débit IMMÉDIAT : l'achat sort du compte le
        jour même. Reporter d'office la date de valeur au 4 du mois suivant
        fausserait leur solde à chaque saisie. On se fie donc à ce que les
        données montrent (voir carte_a_debit_differe), plutôt qu'à un réglage
        de plus à comprendre.

        L'opération en cours de modification compte elle aussi : corriger le
        type d'un achat déjà daté du 4 du mois suivant doit pouvoir revenir à
        cette date-là, même si rien d'autre ne l'atteste.

        Sur une base encore vide, la réponse est « non » : la date de valeur
        suit la date d'achat, ce qui est vrai pour la majorité des cartes et
        reste corrigeable à la main."""
        def differee(t: dict) -> bool:
            return bool(t.get("date_valeur") and t.get("date")
                        and t["date_valeur"] > t["date"]
                        and "carte" in (t.get("type") or "").lower())

        return differee(self.tx or {}) or carte_a_debit_differe(self.all_tx)

    def _sync_date_valeur(self):
        """Aligne la date de valeur sur le type d'opération choisi.

        « Carte bancaire » en DÉBIT = débit différé : la banque regroupe les
        achats et les prélève le 4 du mois suivant, c'est donc à cette date
        que l'opération entre dans le solde.

        En CRÉDIT, il n'y a pas de débit différé : un remboursement par carte
        est porté directement au compte courant, il ne vient jamais réduire
        l'encours de la carte. Sa date de valeur suit donc la date
        d'opération, comme pour les autres types.

        Ne fait rien si la date de valeur a été saisie à la main."""
        est_carte = (self.type_combo.currentData() == "Carte bancaire"
                     and self.rb_debit.isChecked()
                     and self._compte_en_debit_differe())
        # isVisibleTo (et non isVisible) : tant que la fenêtre n'est pas encore
        # ouverte, isVisible() renvoie toujours False et le rappel resterait
        # affiché à tort après un changement de sens.
        if est_carte != self.dv_hint.isVisibleTo(self):
            self.dv_hint.setVisible(est_carte)
            self.adjustSize()          # laisse la place au rappel affiché
        if self._dv_user_edited:
            return
        d_op = self.date_edit.date()
        if est_carte:
            # Même calendrier que les achats carte déjà passés sur ce compte.
            iso = regle_debit_differe(self.all_tx)(d_op.toString("yyyy-MM-dd"))
            nouvelle = QDate.fromString(iso, "yyyy-MM-dd")
        else:
            nouvelle = d_op
        self._dv_updating = True
        self.date_val.setDate(nouvelle)
        self._dv_updating = False

    def _validate_and_accept(self):
        """Vérifie la saisie avant de fermer. La validation vit ICI (et non
        chez les appelants) pour s'appliquer partout : ajout, modification,
        depuis la vue Opérations, Catégories ou la Recherche."""
        if not self.libelle.text().strip():
            QMessageBox.warning(self, "Libellé manquant", LIBELLE_MANQUANT)
            self.libelle.setFocus()
            return
        if self.montant.value() < 0.005:
            QMessageBox.warning(self, "Montant manquant", MONTANT_MANQUANT)
            self.montant.setFocus()
            return
        # Recette enregistrée en dépense : on demande confirmation au lieu de
        # refuser, car l'utilisateur peut avoir une raison (une régularisation).
        # Le bouton par défaut est « Non » : une entrée sur laquelle on valide
        # sans lire ne passe pas en force.
        alerte = alerte_sens_saisie(self.type_combo.currentData(),
                                    self.cat.currentText().strip(),
                                    -self.montant.value()
                                    if self.rb_debit.isChecked()
                                    else self.montant.value())
        if alerte:
            # Boutons qui disent l'action (audit du 08/10/2026 : Oui / Non).
            if not confirmer(self, "Sens de l'opération", alerte,
                             action="Enregistrer quand même",
                             garder="Corriger le sens"):
                # On ramène l'utilisateur sur le choix du sens : c'est là que
                # se corrige l'erreur en un clic.
                self.rb_credit.setFocus()
                return
        self.accept()

    def _enregistrer_et_continuer(self):
        """« Enregistrer et nouvelle » : même validation que « OK », plus un
        drapeau que l'appelant regarde pour rouvrir une fenêtre vide. Si la
        saisie est refusée, la fenêtre reste ouverte et rien n'est enchaîné."""
        self.enchainer = True
        self._validate_and_accept()
        if self.result() != QDialog.Accepted:
            self.enchainer = False

    def _update_subcat_list(self, categorie: str):
        """Repeuple la liste des sous-catégories proposées en fonction
        de la catégorie sélectionnée. Préserve la valeur saisie par l'utilisateur."""
        current_text = self.sous_cat.currentText()
        cat = (categorie or "").strip()
        items = list(self._subcat_by_cat.get(cat, []))
        items.sort()
        # Si la catégorie est inconnue, on propose toutes les sous-catégories
        if not items:
            items = list(self._all_subcats)
        self.sous_cat.blockSignals(True)
        self.sous_cat.clear()
        self.sous_cat.addItems(items)
        # Restaurer la saisie courante (texte libre permis)
        self.sous_cat.setCurrentText(current_text)
        self.sous_cat.blockSignals(False)

    def keyPressEvent(self, event):
        """Entrée juste après le montant passe au libellé tant qu'il est vide,
        au lieu d'enregistrer et de le réclamer (12-12-2026, retour d'un
        utilisateur). Libellé rempli : Entrée enregistre, comme partout."""
        if (event.key() in (Qt.Key_Return, Qt.Key_Enter)
                and self.focusWidget() is self.montant
                and not self.libelle.text().strip()):
            self.montant.interpretText()
            self.libelle.setFocus(Qt.TabFocusReason)
            return
        super().keyPressEvent(event)

    def _apply_libelle_profile(self, libelle: str):
        """Quand un libellé connu est choisi dans l'autocomplétion, pré-remplit
        catégorie, sous-catégorie et type d'après l'historique, et le montant
        si aucun n'a encore été saisi."""
        prof = self._lib_profiles.get((libelle or "").strip())
        if not prof:
            return
        # Montant : seulement si l'utilisateur n'a rien saisi (toujours à 0)
        if self.montant.value() == 0 and prof["montant"]:
            self.montant.setValue(abs(prof["montant"]))
            (self.rb_credit if prof["montant"] >= 0 else self.rb_debit).setChecked(True)
        categorie, sous_cat = prof["categorie"], prof["sous_cat"]
        # Une règle auto dit le classement voulu aujourd'hui : elle passe
        # avant l'historique (contrôle du 16-12-2026). Sans sous-catégorie,
        # elle garde celle de l'historique si la catégorie est la même.
        regle = self._regle_pour(libelle)
        if regle is not None and regle.get("categorie"):
            if regle["categorie"] != categorie:
                sous_cat = ""
            categorie = regle["categorie"]
            sous_cat = regle.get("sous_cat") or sous_cat
        if categorie:
            self.cat.setCurrentText(categorie)   # déclenche le filtre sous-cat
        if sous_cat:
            self.sous_cat.setCurrentText(sous_cat)
        if prof["type"]:
            idx = self.type_combo.findData(prof["type"])
            if idx >= 0:
                self.type_combo.setCurrentIndex(idx)

    def _regle_pour(self, libelle: str):
        """La règle auto qui classerait une opération à ce libellé, dans le
        sens et au montant déjà saisis, ou None."""
        if not self._regles:
            return None
        montant = self.montant.value()
        signe = 1 if self.rb_credit.isChecked() else -1
        tx = {"libelle": libelle, "montant": signe * (montant or 0.01)}
        return regle_qui_s_applique(tx, self._regles)

    def _set_rule_rows_visible(self, visible: bool):
        for lbl, w in self._rule_rows:
            lbl.setVisible(visible)
            w.setVisible(visible)

    def _set_rec_rows_visible(self, visible: bool):
        for lbl, w in self._rec_rows:
            lbl.setVisible(visible)
            w.setVisible(visible)

    def _on_create_rec_toggled(self, checked: bool):
        self._set_rec_rows_visible(checked)
        if checked:
            # Pré-remplir le jour du mois avec celui de la date d'opération
            try:
                day = self.date_edit.date().day()
                self.rec_day.setValue(day)
            except Exception:
                pass
            self.adjustSize()

    def _on_create_rule_toggled(self, checked: bool):
        self._set_rule_rows_visible(checked)
        if checked:
            # Si l'utilisateur n'a pas modifié le motif, on le remet à jour
            if not self._pattern_user_edited:
                self.rule_pattern.setText(self.libelle.text())
            self._update_match_info()
            self.adjustSize()

    def _maybe_update_pattern_default(self, txt: str):
        if not self._pattern_user_edited:
            self.rule_pattern.setText(txt)

    def _update_match_info(self):
        if not self.create_rule.isChecked():
            self.rule_match_info.setText("")
            return
        pat = self.rule_pattern.text().strip().lower()
        if not pat:
            self.rule_match_info.setText("")
            return
        use_amt = self.rule_use_amount.isChecked()
        amt = self.montant.value() if use_amt else None
        want_credit = self.rb_credit.isChecked()   # la règle suivra ce sens

        matches = []
        for t in self.all_tx:
            # Même texte et même comparaison que la règle elle-même
            # (rules.texte_des_regles : informations du relevé comprises).
            if deaccent(pat) not in texte_des_regles(t):
                continue
            m_tx = t.get("montant", 0)
            if (m_tx > 0) != want_credit:
                continue
            if amt is not None and abs(abs(m_tx) - amt) > 0.005:
                continue
            matches.append(t)

        if not matches:
            self.rule_match_info.setText("Aucune autre opération ne correspond pour l'instant.")
            self.rule_match_info.setStyleSheet(f"color:{T['texte_discret']}; font-size:10pt")
            return

        suffix = f" au montant exact de {fmt_euro(amt)}" if amt is not None else ""
        cats = sorted({t.get("categorie", "") for t in matches})
        already_classed = [c for c in cats if c not in ("", "Non classé")]
        n = len(matches)
        msg = f"{pluriel(n, 'opération', 'opérations')} {accorde(n, 'correspondante', 'correspondantes')}{suffix}."
        if len(cats) > 1 and already_classed:
            msg += f" ⚠️ Catégories existantes : {', '.join(f'« {c} »' for c in already_classed)}."
            self.rule_match_info.setStyleSheet(f"color:{T['debit']}; font-size:10pt; font-weight:600")
        else:
            self.rule_match_info.setStyleSheet(f"color:{T['credit']}; font-size:10pt")
        self.rule_match_info.setText(msg)

    def values(self) -> dict:
        montant = self.montant.value()
        if self.rb_debit.isChecked():
            montant = -montant
        d = self.date_edit.date().toString("yyyy-MM-dd")
        dv = self.date_val.date().toString("yyyy-MM-dd")
        # Champs récurrent
        rec_end = self.rec_end.date()
        rec_end_str = rec_end.toString("yyyy-MM-dd") if rec_end > SANS_DATE_DE_FIN else None
        valeurs = {
            "date":        d,
            "date_valeur": dv,
            "libelle":     self.libelle.text().strip(),
            "libelle_op":  self.libelle.text().strip(),
            "type":        self.type_combo.currentData(),
            "categorie":   self.cat.currentText().strip() or "Non classé",
            "sous_cat":    self.sous_cat.currentText().strip(),
            "info":        self.note.text().strip(),
            "montant":     montant,
            "pointee":     1 if self.pointee.isChecked() else 0,
            # Pointée = confirmée par la banque : ce n'est plus une prévision.
            "prevue":      1 if (self.prevue.isChecked()
                                 and not self.pointee.isChecked()) else 0,
            "_create_rule": self.create_rule.isChecked(),
            "_rule": {
                "pattern":      self.rule_pattern.text().strip() or self.libelle.text().strip(),
                "amount":       (self.montant.value() if self.rule_use_amount.isChecked() else None),
                "no_overwrite": 1 if self.rule_no_overwrite.isChecked() else 0,
            },
            "_create_recurring": self.create_recurring.isChecked(),
            "_recurring": {
                "frequency":    self.rec_freq.currentData(),
                "day_of_month": self.rec_day.value(),
                "start_date":   d,
                "end_date":     rec_end_str,
                "actif":        1,
            },
        }
        # La référence n'est renvoyée QUE pour un chèque : pour un prélèvement
        # ou un virement importé, elle contient l'identifiant interne de la
        # banque, qui sert à reconnaître les doublons à l'import — la
        # modification d'une telle opération ne doit pas l'effacer.
        if self._est_un_cheque():
            valeurs["reference"] = self.num_cheque.text().strip()
        return valeurs


# ─────────────────────────────────────────────────────────────────────────────
# Changer la catégorie de plusieurs opérations (clic droit de la liste)
# ─────────────────────────────────────────────────────────────────────────────

class CategorieEnMasseDialog(QDialog):
    """Demande la catégorie (et la sous-catégorie) à donner à toutes les
    opérations sélectionnées. Pré-remplie si elles partagent déjà la même."""

    def __init__(self, parent=None, nombre: int = 1,
                 categories: list[str] = None,
                 all_transactions: list[dict] = None,
                 categorie: str = "", sous_cat: str = ""):
        super().__init__(parent)
        self.setWindowTitle("Changer la catégorie")
        self.setMinimumWidth(420)
        layout = QFormLayout(self)

        quoi = "cette opération" if nombre == 1 else f"ces {nombre} opérations"
        self.lbl_quoi = QLabel(f"Nouvelle catégorie pour {quoi} :")
        layout.addRow(self.lbl_quoi)

        # Même liste et même liberté que dans le formulaire d'une opération :
        # on peut taper une catégorie nouvelle.
        self.cat = QComboBox()
        self.cat.setEditable(True)
        garder_la_frappe(self.cat)
        self.cat.addItems(sorted(set(categories)) if categories
                          else sorted(CATEGORIES_DEFAUT))
        self.cat.setCurrentText(categorie)
        layout.addRow("Catégorie :", self.cat)

        # Sous-catégories déjà employées, rangées par catégorie : la liste
        # proposée suit la catégorie choisie.
        self._subcat_by_cat: dict[str, set[str]] = {}
        for t in all_transactions or []:
            c = (t.get("categorie") or "").strip()
            sc = (t.get("sous_cat") or "").strip()
            if c and sc:
                self._subcat_by_cat.setdefault(c, set()).add(sc)
        self.sous_cat = QComboBox()
        self.sous_cat.setEditable(True)
        garder_la_frappe(self.sous_cat)
        self.sous_cat.lineEdit().setMaxLength(80)
        self.sous_cat.setInsertPolicy(QComboBox.NoInsert)
        layout.addRow("Sous-catégorie :", self.sous_cat)
        aide = QLabel("Laissée vide, la sous-catégorie actuelle est effacée.")
        aide.setStyleSheet(f"color: {T['texte_discret']}")
        layout.addRow(aide)

        self.btns = boutons_enregistrer_annuler()
        self.btn_ok = self.btns.button(QDialogButtonBox.Ok)
        self.btn_ok.setText("Appliquer")
        self.btns.accepted.connect(self.accept)
        self.btns.rejected.connect(self.reject)
        layout.addRow(self.btns)

        self.cat.currentTextChanged.connect(self._categorie_changee)
        self._categorie_changee(categorie)
        self.sous_cat.setCurrentText(sous_cat)

    def _categorie_changee(self, texte: str):
        """Repeuple les sous-catégories proposées et n'autorise « Appliquer »
        qu'avec une catégorie."""
        saisie = self.sous_cat.currentText()
        self.sous_cat.blockSignals(True)
        self.sous_cat.clear()
        self.sous_cat.addItems(sorted(self._subcat_by_cat.get(texte.strip(), set())))
        self.sous_cat.setCurrentText(saisie)
        self.sous_cat.blockSignals(False)
        self.btn_ok.setEnabled(bool(texte.strip()))

    def values(self) -> tuple[str, str]:
        """(catégorie, sous-catégorie), sans espaces autour."""
        return self.cat.currentText().strip(), self.sous_cat.currentText().strip()


# ─────────────────────────────────────────────────────────────────────────────
# Ventilation d'une opération en plusieurs catégories (branche d'essai)
# ─────────────────────────────────────────────────────────────────────────────

class _LignePart:
    """Une ligne de la fenêtre de ventilation : catégorie, sous-catégorie,
    montant (en positif : le sens est celui de l'opération), bouton ✕."""

    def __init__(self, categories: list[str]):
        self.widget = QWidget()
        lay = QHBoxLayout(self.widget)
        lay.setContentsMargins(0, 0, 0, 0)
        self.cat = QComboBox()
        self.cat.setEditable(True)
        garder_la_frappe(self.cat)
        self.cat.addItems(categories)
        self.cat.setCurrentText("")
        self.cat.lineEdit().setPlaceholderText("Catégorie")
        self.sous_cat = QComboBox()
        self.sous_cat.setEditable(True)
        garder_la_frappe(self.sous_cat)
        self.sous_cat.lineEdit().setMaxLength(80)
        self.sous_cat.setInsertPolicy(QComboBox.NoInsert)
        self.sous_cat.lineEdit().setPlaceholderText("Sous-catégorie (facultative)")
        self.montant = MontantSpinBox()
        self.montant.setRange(0.0, 1_000_000.0)
        self.montant.setDecimals(2)
        self.montant.setSuffix(" €")
        self.montant.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.montant.setMinimumWidth(120)
        self.btn_retirer = QPushButton("✕")
        self.btn_retirer.setAutoDefault(False)      # Entrée enregistre
        self.btn_retirer.setFixedWidth(32)
        self.btn_retirer.setToolTip("Retirer cette part")
        # Caché sur la première ligne, il garde sa place : les colonnes des
        # lignes restent alignées.
        politique = self.btn_retirer.sizePolicy()
        politique.setRetainSizeWhenHidden(True)
        self.btn_retirer.setSizePolicy(politique)
        lay.addWidget(self.cat, 3)
        lay.addWidget(self.sous_cat, 3)
        lay.addWidget(self.montant, 2)
        lay.addWidget(self.btn_retirer)


class VentilationDialog(SaisieProtegee, QDialog):
    """Répartit une opération entre plusieurs catégories (un ticket de
    100 € : 70 € Alimentation, 30 € Maison).

    La PREMIÈRE part se calcule toute seule : c'est le reste du montant une
    fois les autres parts saisies. La somme est donc toujours juste, sans
    calcul à faire. On saisit les montants en positif, le sens (débit ou
    crédit) est celui de l'opération. `values()` rend les parts signées,
    prêtes pour Database.enregistrer_parts ; une liste vide si l'on a choisi
    « Ne plus ventiler »."""

    def __init__(self, parent, tx: dict, parts: list[dict],
                 categories: list[str], all_transactions: list[dict] = None):
        super().__init__(parent)
        self.setWindowTitle("Ventiler l'opération")
        self.setMinimumWidth(620)
        self.tx = tx
        self._signe = -1 if (tx.get("montant") or 0) < 0 else 1
        self._total_centimes = round(abs(tx.get("montant") or 0) * 100)
        self._vider = False
        self._categories = sorted(set(categories or CATEGORIES_DEFAUT)
                                  - {"Transaction exclue"})
        self._sc_par_cat, self._sc_toutes = sous_categories_connues(
            all_transactions or [])

        layout = QVBoxLayout(self)
        entete = QLabel(
            f"<b>{_echapper(tx.get('libelle') or '—')}</b> — "
            f"{fmt_date_fr(tx.get('date') or '')} — "
            f"{fmt_euro(tx.get('montant') or 0)}")
        entete.setWordWrap(True)
        layout.addWidget(entete)
        aide = QLabel(
            "Répartissez cette opération entre plusieurs catégories. Saisissez "
            "les parts à partir de la deuxième : la première prend "
            "automatiquement le reste du montant. Le solde et le pointage ne "
            "changent pas. Le Budget, les Catégories et le Bilan comptent "
            "chaque part dans sa catégorie.")
        aide.setWordWrap(True)
        aide.setStyleSheet(f"color: {T['texte_discret']}")
        layout.addWidget(aide)

        self._zone = QVBoxLayout()
        self._zone.setSpacing(4)
        layout.addLayout(self._zone)
        self.lignes: list[_LignePart] = []

        self.btn_ajouter = QPushButton("➕ Ajouter une part")
        self.btn_ajouter.setToolTip("Ajoute une ligne pour une catégorie de plus.")
        self.btn_ajouter.clicked.connect(lambda: self._ajouter_ligne())
        # Entrée enregistre, même quand le curseur est arrivé sur ce bouton
        # en quittant un montant ; la barre d'espace ajoute une part.
        self.btn_ajouter.setAutoDefault(False)
        ligne_ajout = QHBoxLayout()
        ligne_ajout.addWidget(self.btn_ajouter)
        ligne_ajout.addStretch(1)
        layout.addLayout(ligne_ajout)

        self.lbl_reste = QLabel()
        self.lbl_reste.setWordWrap(True)
        layout.addWidget(self.lbl_reste)

        self.btns = boutons_enregistrer_annuler()
        self.btn_ok = self.btns.button(QDialogButtonBox.Ok)
        self.btns.accepted.connect(self.accept)
        self.btns.rejected.connect(self.reject)
        self.btn_ne_plus_ventiler = self.btns.addButton(
            "Ne plus ventiler", QDialogButtonBox.ResetRole)
        self.btn_ne_plus_ventiler.setToolTip(
            "Efface les parts : l'opération retrouve sa seule catégorie.")
        self.btn_ne_plus_ventiler.clicked.connect(self._ne_plus_ventiler)
        self.btn_ne_plus_ventiler.setAutoDefault(False)
        self.btn_ne_plus_ventiler.setVisible(bool(parts))
        layout.addWidget(self.btns)

        # Pré-remplissage : les parts déjà enregistrées, sinon deux lignes,
        # la première dans la catégorie de l'opération.
        if parts:
            for p in parts:
                self._ajouter_ligne(p.get("categorie", ""), p.get("sous_cat", ""),
                                    abs(p.get("montant") or 0))
        else:
            self._ajouter_ligne(tx.get("categorie", ""), tx.get("sous_cat", ""))
            self._ajouter_ligne()
        self._maj()
        self._photographier_saisie()

    # ── Lignes ─────────────────────────────────────────────────────
    def _ajouter_ligne(self, categorie: str = "", sous_cat: str = "",
                       montant: float = 0.0):
        ligne = _LignePart(self._categories)
        premiere = not self.lignes
        if premiere:
            # Calculée : le reste du montant, jamais saisie.
            ligne.montant.setReadOnly(True)
            ligne.montant.setButtonSymbols(MontantSpinBox.NoButtons)
            ligne.montant.setToolTip(
                "Calculée : le montant de l'opération moins les autres parts.")
            # Fond ivoire et non blanc : le blanc dit « on tape ici ».
            ligne.montant.setStyleSheet(
                f"QDoubleSpinBox {{ background: {T['carte']}; }}")
            ligne.montant.setFocusPolicy(Qt.NoFocus)
        ligne.cat.currentTextChanged.connect(
            lambda texte, l=ligne: self._categorie_changee(l, texte))
        ligne.sous_cat.currentTextChanged.connect(lambda _t: self._maj())
        ligne.montant.valueChanged.connect(lambda _v: self._maj())
        ligne.btn_retirer.clicked.connect(lambda _c=False, l=ligne: self._retirer(l))
        ligne.cat.setCurrentText(categorie)
        self._categorie_changee(ligne, categorie)
        ligne.sous_cat.setCurrentText(sous_cat)
        if not premiere:
            ligne.montant.setValue(montant)
        self.lignes.append(ligne)
        self._zone.addWidget(ligne.widget)
        if not premiere and getattr(self, "_saisie_initiale", None) is not None:
            ligne.cat.setFocus()
        self._maj()
        if self.isVisible():
            ligne.widget.show()
            self._agrandir()

    def _agrandir(self):
        """Grandit la fenêtre quand une part de plus n'y tient pas : sans
        cela les lignes s'écrasaient les unes sur les autres."""
        mise_en_page = self.layout()
        mise_en_page.activate()
        besoin = mise_en_page.totalMinimumSize().height()
        if mise_en_page.hasHeightForWidth():
            besoin = max(besoin, mise_en_page.totalHeightForWidth(self.width()))
        if besoin > self.height():
            self.resize(self.width(), besoin)

    def _retirer(self, ligne: _LignePart):
        if ligne is self.lignes[0] or len(self.lignes) <= 2:
            return
        self.lignes.remove(ligne)
        self._zone.removeWidget(ligne.widget)
        ligne.widget.deleteLater()
        self._maj()

    def _categorie_changee(self, ligne: _LignePart, texte: str):
        """Les sous-catégories proposées suivent la catégorie choisie."""
        saisie = ligne.sous_cat.currentText()
        ligne.sous_cat.blockSignals(True)
        ligne.sous_cat.clear()
        ligne.sous_cat.addItems(self._sc_par_cat.get(texte.strip(), self._sc_toutes))
        ligne.sous_cat.setCurrentText(saisie)
        ligne.sous_cat.blockSignals(False)
        self._maj()

    # ── Calcul du reste et validation ──────────────────────────────
    def _reste_centimes(self) -> int:
        autres = sum(round(l.montant.value() * 100) for l in self.lignes[1:])
        return self._total_centimes - autres

    def _maj(self):
        if not self.lignes or not hasattr(self, "btn_ok"):
            return
        reste = self._reste_centimes()
        premiere = self.lignes[0].montant
        premiere.blockSignals(True)
        premiere.setValue(max(reste, 0) / 100)
        premiere.blockSignals(False)
        for l in self.lignes:
            l.btn_retirer.setEnabled(l is not self.lignes[0] and len(self.lignes) > 2)
            l.btn_retirer.setVisible(l is not self.lignes[0])

        manque_cat = any(not l.cat.currentText().strip() for l in self.lignes)
        part_vide = any(round(l.montant.value() * 100) <= 0 for l in self.lignes[1:])
        if reste <= 0:
            texte = ("Les autres parts dépassent le montant de l'opération "
                     f"({fmt_euro(self._total_centimes / 100)}) : réduisez-les.")
            couleur = T["debit"]
        elif manque_cat:
            texte = "Choisissez une catégorie pour chaque part."
            couleur = T["texte_discret"]
        elif part_vide:
            texte = "Indiquez le montant de chaque part, à partir de la deuxième."
            couleur = T["texte_discret"]
        else:
            texte = (f"Première part : le reste du montant, "
                     f"{fmt_euro(reste / 100)}.")
            couleur = T["texte_discret"]
        self.lbl_reste.setText(texte)
        self.lbl_reste.setStyleSheet(f"color: {couleur}")
        self.btn_ok.setEnabled(reste > 0 and not manque_cat and not part_vide)

    def values(self) -> list[dict]:
        if self._vider:
            return []
        parts = []
        for i, l in enumerate(self.lignes):
            centimes = (self._reste_centimes() if i == 0
                        else round(l.montant.value() * 100))
            parts.append({"categorie": l.cat.currentText().strip(),
                          "sous_cat": l.sous_cat.currentText().strip(),
                          "montant": self._signe * centimes / 100})
        return parts

    # ── Boutons ────────────────────────────────────────────────────
    def _ne_plus_ventiler(self):
        categorie = self.tx.get("categorie") or "Non classé"
        if not confirmer(
                self, "Ne plus ventiler",
                f"Les parts seront effacées : l'opération comptera de nouveau "
                f"en entier dans « {categorie} ». Vous pourrez la ventiler "
                "de nouveau ensuite.",
                action="Ne plus ventiler", garder="Garder les parts"):
            return
        self._vider = True
        self.accept()
        self._vider = False

    def accept(self):
        # Les garde-fous de la base (somme, « Transaction exclue ») sont
        # aussi ceux de la fenêtre ; s'ils refusaient tout de même, la
        # fenêtre reste ouverte avec la saisie.
        try:
            SaisieProtegee.accept(self)
        except ValueError as e:
            QMessageBox.warning(self, "Ventilation non enregistrée",
                                erreur_en_clair(e))


def _echapper(texte: str) -> str:
    """Un libellé de relevé peut contenir « < » ou « & » : on l'écrit tel
    quel dans un texte mis en forme."""
    return (texte.replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


# ─────────────────────────────────────────────────────────────────────────────
# Dialogue de paramètres (solde initial)
# ─────────────────────────────────────────────────────────────────────────────

class SettingsDialog(SaisieProtegee, QDialog):
    def __init__(self, parent=None, initial_date: str = "2025-01-01",
                 initial_balance: float = 0.0, nom_compte: str = "",
                 avance: bool = False, theme_actuel: str = "clair",
                 taille_actuelle: str = TAILLE_NORMALE,
                 tailles_possibles: tuple = tuple(TAILLES)):
        super().__init__(parent)
        # Action demandée par un bouton de la partie « Avancé » (« exporter »
        # ou « restaurer »), lancée par la fenêtre principale une fois
        # celle-ci refermée. None : aucune.
        self.action_avancee: Optional[str] = None
        self.setWindowTitle(f"Paramètres — {nom_compte}" if nom_compte
                            else "Paramètres")
        self.setMinimumWidth(440)

        layout = QFormLayout(self)

        info = QLabel(
            "Le solde de départ est utilisé pour calculer le solde réel du compte.\n"
            "Indiquez le solde de votre relevé bancaire à la date choisie."
            + (f"\n\nCe réglage ne concerne que le compte « {nom_compte} »."
               if nom_compte else "")
        )
        info.setWordWrap(True)
        info.setStyleSheet(f"color:{T['texte_secondaire']}; padding:6px; background:{T['info_fond']}; border:1px solid {T['info_cadre']}")
        layout.addRow(info)

        self.initial_date = QDateEdit()
        self.initial_date.setCalendarPopup(True)
        calendrier_lisible(self.initial_date)
        self.initial_date.setDisplayFormat("dd/MM/yyyy")
        try:
            self.initial_date.setDate(QDate.fromString(initial_date, "yyyy-MM-dd"))
        except Exception:
            self.initial_date.setDate(QDate(2025, 1, 1))
        layout.addRow("Date de départ :", self.initial_date)

        self.initial_balance = MontantSpinBox()
        self.initial_balance.setRange(-1_000_000.0, 1_000_000.0)
        self.initial_balance.setDecimals(2)
        self.initial_balance.setSuffix(" €")
        self.initial_balance.setValue(initial_balance)
        layout.addRow("Solde de départ :", self.initial_balance)

        # Apparence : clair ou sombre (décision de l'auteur du 12/10/2026).
        # Le choix vaut pour toute l'application, pas pour ce seul compte, et
        # ne s'applique qu'au prochain démarrage (voir comptesbudget/theme.py).
        filet_apparence = QFrame()
        filet_apparence.setFrameShape(QFrame.HLine)
        filet_apparence.setStyleSheet(f"color:{T['filet']}")
        layout.addRow(filet_apparence)
        layout.addRow(QLabel("<b>Apparence</b>"))
        self.radio_clair = QRadioButton("Clair")
        self.radio_sombre = QRadioButton("Sombre")
        self._groupe_theme = QButtonGroup(self)
        self._groupe_theme.addButton(self.radio_clair)
        self._groupe_theme.addButton(self.radio_sombre)
        (self.radio_sombre if theme_actuel == "sombre"
         else self.radio_clair).setChecked(True)
        ligne_theme = QHBoxLayout()
        ligne_theme.addWidget(self.radio_clair)
        ligne_theme.addWidget(self.radio_sombre)
        ligne_theme.addStretch()
        layout.addRow("Thème :", ligne_theme)
        self.radios_taille = {}
        self._groupe_taille = QButtonGroup(self)
        ligne_taille = QHBoxLayout()
        for nom, (libelle, _facteur) in TAILLES.items():
            radio = QRadioButton(libelle)
            radio.setChecked(nom == taille_actuelle)
            if nom not in tailles_possibles and nom != taille_actuelle:
                radio.setEnabled(False)
                radio.setToolTip("Trop grande pour cet écran : la fenêtre "
                                 "de Pécule n'y tiendrait pas.")
            self._groupe_taille.addButton(radio)
            self.radios_taille[nom] = radio
            ligne_taille.addWidget(radio)
        ligne_taille.addStretch()
        layout.addRow("Taille du texte :", ligne_taille)
        note_theme = QLabel(
            "Pour tous les comptes. Les changements s'appliquent au prochain "
            "démarrage de Pécule.")
        note_theme.setWordWrap(True)
        note_theme.setStyleSheet(f"color:{T['texte_secondaire']}")
        layout.addRow(note_theme)

        if avance:
            # Export et restauration JSON : sortis du menu de gauche le
            # 15/09/2026. Ils servent à transférer ou fusionner deux
            # installations de Pécule, pas à l'usage de tous les jours.
            filet = QFrame()
            filet.setFrameShape(QFrame.HLine)
            filet.setStyleSheet(f"color:{T['filet']}")
            layout.addRow(filet)
            titre = QLabel("<b>Avancé</b>")
            layout.addRow(titre)
            explication = QLabel(
                "Pour transférer toutes vos données vers une autre "
                "installation de Pécule, ou fusionner deux installations. "
                "Pour une simple sauvegarde, préférez « Sauvegarde "
                "externe », dans « Mes données… » du bandeau de gauche.")
            explication.setWordWrap(True)
            explication.setStyleSheet(f"color:{T['texte_secondaire']}")
            layout.addRow(explication)
            ligne = QHBoxLayout()
            # Les boutons disent à quoi ils servent, pas le format du fichier
            # (« Exporter (JSON)… » jusqu'au 30/09/2026).
            self.btn_exporter_json = QPushButton(BOUTON_EXPORTER)
            self.btn_exporter_json.setToolTip(
                "Écrit un fichier qui contient tout : opérations, règles, "
                "budgets, récurrences, réglages et factures jointes, à "
                "réimporter dans une autre installation de Pécule")
            self.btn_exporter_json.clicked.connect(
                lambda: self._choisir_avance("exporter"))
            ligne.addWidget(self.btn_exporter_json)
            self.btn_restaurer_json = QPushButton(BOUTON_FUSIONNER)
            self.btn_restaurer_json.setToolTip(
                "Réimporte un fichier écrit par « Exporter vers une autre "
                "installation », en le fusionnant : pour chaque opération, "
                "règle ou récurrence, la version la plus récente est conservée")
            self.btn_restaurer_json.clicked.connect(
                lambda: self._choisir_avance("restaurer"))
            ligne.addWidget(self.btn_restaurer_json)
            ligne.addStretch()
            layout.addRow(ligne)

        self.btns = boutons_enregistrer_annuler()
        self.btns.accepted.connect(self.accept)
        self.btns.rejected.connect(self.reject)
        layout.addRow(self.btns)
        self._photographier_saisie()

    def values(self) -> tuple[str, float]:
        return (self.initial_date.date().toString("yyyy-MM-dd"),
                self.initial_balance.value())

    def theme_choisi(self) -> str:
        """« clair » ou « sombre », tel que coché."""
        return "sombre" if self.radio_sombre.isChecked() else "clair"

    def taille_choisie(self) -> str:
        """Le nom de la taille cochée (voir theme.TAILLES)."""
        return next(nom for nom, radio in self.radios_taille.items()
                    if radio.isChecked())

    def _etat_saisie(self):
        # Le thème et la taille comptent aussi : changés puis abandonnés par
        # Annuler, ils ne doivent pas se perdre sans un mot.
        try:
            return (self.values(), self.theme_choisi(), self.taille_choisie())
        except Exception:
            return None

    def _choisir_avance(self, action: str) -> None:
        """Retient l'action et ferme SANS valider : les réglages saisis ne
        sont pas enregistrés, et la restauration pourra changer le solde
        de départ sans que cette fenêtre le réécrive ensuite."""
        self.action_avancee = action
        # Choix explicite : on ferme sans la question des saisies.
        QDialog.reject(self)


# ─────────────────────────────────────────────────────────────────────────────
# Dialogue de gestion des comptes
# ─────────────────────────────────────────────────────────────────────────────

class ComptesDialog(QDialog):
    """Ajouter, renommer ou supprimer un compte bancaire.

    Chaque compte a ses propres opérations, budgets, récurrences et solde de
    départ. Les règles automatiques, les catégories et les libellés restent
    communs à tous les comptes : une règle écrite une fois sert partout."""

    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Mes comptes")
        self.setMinimumWidth(460)

        lay = QVBoxLayout(self)

        info = QLabel(
            "Chaque compte a ses propres opérations, budgets et prévisionnel.\n"
            "Les règles automatiques et les catégories sont communes à tous "
            "les comptes.")
        info.setWordWrap(True)
        info.setStyleSheet(f"color:{T['texte_secondaire']}; padding:6px; background:{T['info_fond']}; "
                           f"border:1px solid {T['info_cadre']}")
        lay.addWidget(info)

        self.liste = QListWidget()
        self.liste.setMinimumHeight(140)
        lay.addWidget(self.liste)

        barre = QHBoxLayout()
        for texte, slot in (("➕ Ajouter", self.ajouter),
                            ("✏️ Renommer", self.renommer),
                            ("🗑 Supprimer", self.supprimer),
                            ("⬆ Monter", self.monter),
                            ("⬇ Descendre", self.descendre)):
            b = QPushButton(texte)
            b.clicked.connect(slot)
            barre.addWidget(b)
        barre.addStretch()
        lay.addLayout(barre)

        btns = QDialogButtonBox(QDialogButtonBox.Close)
        btns.rejected.connect(self.accept)
        lay.addWidget(btns)

        self.remplir()

    def remplir(self):
        self.liste.clear()
        for rang, r in enumerate(self.db.list_comptes()):
            n = self.db.nb_operations(r["id"])
            actuel = " (affiché)" if r["id"] == self.db.compte_id else ""
            # Le compte du haut est celui que Pécule ouvre au lancement : le
            # dire ici, sinon « Monter / Descendre » n'aurait l'air que d'un
            # rangement cosmétique.
            depart = " — ouvert au lancement" if rang == 0 else ""
            item = QListWidgetItem(
                f"{r['nom']} — {pluriel(n, 'opération', 'opérations')}{actuel}{depart}")
            item.setData(Qt.UserRole, r["id"])
            self.liste.addItem(item)
            if r["id"] == self.db.compte_id:
                self.liste.setCurrentItem(item)

    def monter(self):
        self._deplacer(-1)

    def descendre(self):
        self._deplacer(1)

    def _deplacer(self, sens: int):
        cid = self._compte_choisi()
        if not cid:
            return
        self.db.deplacer_compte(cid, sens)
        self.remplir()
        # Garder la sélection sur le compte déplacé : sans cela, le suivant
        # se retrouve sélectionné et un second clic déplacerait le mauvais.
        for i in range(self.liste.count()):
            if self.liste.item(i).data(Qt.UserRole) == cid:
                self.liste.setCurrentRow(i)
                break

    def _compte_choisi(self) -> str:
        item = self.liste.currentItem()
        return item.data(Qt.UserRole) if item else ""

    def ajouter(self):
        nom, ok = demander_texte(
            self, "Nouveau compte",
            "Nom du compte (par exemple : Compte joint, Livret A) :",
            "Créer")
        nom = (nom or "").strip()
        if not ok or not nom:
            return
        if any(r["nom"].lower() == nom.lower() for r in self.db.list_comptes()):
            QMessageBox.warning(self, "Nom déjà pris",
                                f"Un compte s'appelle déjà « {nom} ».")
            return
        # La date de départ d'un nouveau compte est le 1er janvier de
        # l'année en cours (add_compte) : on dit laquelle, « l'année de
        # départ » ne parlait à personne (contrôle des textes, D1).
        annee = date_depart_par_defaut()[:4]
        solde, ok = demander_montant(
            self, "Solde de départ",
            f"Solde du compte « {nom} » au 1er janvier {annee} :",
            0.0, mini=-1_000_000.0)
        if not ok:
            return
        self.db.add_compte(nom, solde)
        self.remplir()

    def renommer(self):
        cid = self._compte_choisi()
        if not cid:
            return
        ancien = self.db.nom_compte(cid)
        nom, ok = demander_texte(self, "Renommer le compte",
                                 "Nouveau nom :", "Renommer", texte=ancien)
        nom = (nom or "").strip()
        if not ok or not nom or nom == ancien:
            return
        self.db.update_compte(cid, {"nom": nom})
        self.remplir()

    def supprimer(self):
        cid = self._compte_choisi()
        if not cid:
            return
        nom = self.db.nom_compte(cid)
        n = self.db.nb_operations(cid)
        if n == 0:
            ce_qui_part = "Ses budgets et ses récurrences seront"
        elif n == 1:
            ce_qui_part = ("Son opération, ses budgets et ses récurrences "
                           "seront")
        else:
            ce_qui_part = (f"Ses {pluriel(n, 'opération')}, ses budgets et "
                           "ses récurrences seront")
        if not confirmer(
                self, "Supprimer le compte",
                f"Supprimer le compte « {nom} » ?\n\n"
                f"{ce_qui_part} "
                f"définitivement effacés. Cette action est irréversible.",
                action="Supprimer le compte", garder="Garder", danger=True):
            return
        try:
            self.db.delete_compte(cid)
        except ValueError as e:
            QMessageBox.warning(self, "Suppression impossible",
                                erreur_en_clair(e))
            return
        self.remplir()


# ─────────────────────────────────────────────────────────────────────────────
# Dialogue d'archivage des opérations anciennes
# ─────────────────────────────────────────────────────────────────────────────

class ArchivesDialog(QDialog):
    """Met de côté les opérations anciennes, sans rien perdre.

    Les opérations archivées restent dans la base : elles sortent seulement
    des listes, des graphiques et des périodes proposées. Le solde reste juste
    parce que leur total rejoint le solde de départ, qui se décale à la date
    de coupure — comme une banque qui ouvre un relevé sur un solde reporté."""

    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Archiver les opérations anciennes")
        self.setMinimumWidth(640)

        lay = QVBoxLayout(self)

        info = QLabel(
            "Les opérations archivées ne sont pas supprimées : elles restent "
            "dans vos données, simplement mises de côté. Elles disparaissent "
            "des listes, des graphiques et des périodes proposées, mais la "
            "case « Voir les archives » en haut de la fenêtre les remontre "
            "quand vous le souhaitez, et vous pouvez tout rétablir.")
        info.setWordWrap(True)
        info.setStyleSheet(f"color:{T['texte_secondaire']}; padding:6px; background:{T['info_fond']}; "
                           f"border:1px solid {T['info_cadre']}")
        lay.addWidget(info)

        form = QFormLayout()
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        calendrier_lisible(self.date_edit)
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        # Par défaut : la fin de la dernière année entièrement plus vieille
        # que trois ans. Les années restent entières, donc comparables.
        self.date_edit.setDate(QDate(QDate.currentDate().year() - 4, 12, 31))
        self.date_edit.dateChanged.connect(self.rafraichir)
        form.addRow("Archiver jusqu'au (inclus) :", self.date_edit)
        lay.addLayout(form)

        lay.addWidget(QLabel("Comptes concernés :"))
        self.liste = QListWidget()
        self.liste.setMinimumHeight(120)
        lay.addWidget(self.liste)

        self.resume = QLabel()
        self.resume.setWordWrap(True)
        self.resume.setStyleSheet(f"color:{T['texte']}; padding:4px")
        lay.addWidget(self.resume)

        barre = QHBoxLayout()
        self.b_desarchiver = QPushButton("↩ Tout rétablir")
        self.b_desarchiver.setToolTip(
            "Remet à la vue toutes les opérations archivées des comptes cochés")
        self.b_desarchiver.clicked.connect(self.desarchiver)
        barre.addWidget(self.b_desarchiver)
        barre.addStretch()
        lay.addLayout(barre)

        self.btns = QDialogButtonBox()
        self.b_ok = self.btns.addButton("📦 Archiver",
                                        QDialogButtonBox.AcceptRole)
        self.btns.addButton("Fermer", QDialogButtonBox.RejectRole)
        self.btns.accepted.connect(self.archiver)
        self.btns.rejected.connect(self.reject)
        lay.addWidget(self.btns)

        self.remplir_comptes()
        self.rafraichir()

    # ── Contenu ─────────────────────────────────────────────────────
    def remplir_comptes(self):
        self.liste.clear()
        for r in self.db.list_comptes():
            item = QListWidgetItem()
            item.setData(Qt.UserRole, r["id"])
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked)
            self.liste.addItem(item)
        self.liste.itemChanged.connect(lambda _: self.rafraichir())

    def comptes_coches(self) -> list:
        return [self.liste.item(i).data(Qt.UserRole)
                for i in range(self.liste.count())
                if self.liste.item(i).checkState() == Qt.Checked]

    def rafraichir(self):
        """Met à jour ce que chaque compte a déjà archivé, et ce que la date
        choisie ajouterait."""
        jusqua = self.date_edit.date().toString("yyyy-MM-dd")
        total = 0
        for i in range(self.liste.count()):
            item = self.liste.item(i)
            cid = item.data(Qt.UserRole)
            nom = self.db.nom_compte(cid)
            n = self.db.a_archiver(jusqua, cid)
            deja = self.db.nb_archivees(cid)
            coupure = self.db.archive_jusqua(cid)
            txt = f"{nom} — {n} à archiver"
            if deja:
                # « 1 déjà archivée » / « 5 déjà archivées » : accordé au nombre.
                txt += (f"   ({nombre(deja)} déjà {accorde(deja, 'archivée')}, "
                        f"jusqu'au {fmt_date_fr(coupure)})")
            item.setText(txt)
            if item.checkState() == Qt.Checked:
                total += n
        self.total_a_archiver = total
        deja_total = sum(self.db.nb_archivees(c) for c in self.comptes_coches())
        n_ops = pluriel(total, "opération", "opérations")
        alerte = self._alerte_non_pointees(jusqua)
        self.resume.setText(
            f"<b>{n_ops}</b> {accorde(total, 'serait', 'seraient')} "
            f"{accorde(total, 'mise', 'mises')} de côté. "
            f"Le solde bancaire ne changera pas : leur total rejoint le solde "
            f"de départ." + (f"<br><br>⚠ {alerte}" if alerte else ""))
        self.b_ok.setEnabled(total > 0)
        self.b_desarchiver.setEnabled(deja_total > 0)

    def _alerte_non_pointees(self, jusqua: str) -> str:
        """Ce que l'archivage retirerait du solde comptable, ou ""."""
        comptes = self.comptes_coches()
        chiffres = [self.db.non_pointees_a_archiver(jusqua, c) for c in comptes]
        n = sum(c[0] for c in chiffres)
        if not n:
            return ""
        total = sum(c[1] for c in chiffres)
        return (f"{pluriel(n, 'opération', 'opérations')} "
                f"{accorde(n, 'non pointée', 'non pointées')} "
                f"({fmt_euro(total)}) "
                f"{accorde(n, 'sortira', 'sortiront')} du solde comptable. "
                "Pointez-les d'abord, ou choisissez une date plus ancienne.")

    # ── Actions ─────────────────────────────────────────────────────
    def archiver(self):
        jusqua = self.date_edit.date().toString("yyyy-MM-dd")
        comptes = self.comptes_coches()
        if not comptes or not self.total_a_archiver:
            return
        detail = "\n".join(
            f"  • {self.db.nom_compte(c)} : "
            f"{pluriel(self.db.a_archiver(jusqua, c), 'opération', 'opérations')}"
            for c in comptes)
        alerte = self._alerte_non_pointees(jusqua)
        # Rien n'est supprimé, tout se rétablit : l'action reste par défaut,
        # sauf si le solde comptable va changer.
        if not confirmer(
                self, "Archiver",
                f"Mettre de côté les opérations jusqu'au "
                f"{fmt_date_fr(jusqua)} inclus ?\n\n{detail}\n\n"
                f"Rien n'est supprimé : vous pourrez les revoir avec la case "
                f"« Voir les archives », ou tout rétablir."
                + (f"\n\n⚠ {alerte}" if alerte else ""),
                action="Archiver", action_par_defaut=not alerte):
            return
        n = 0
        with self.db.batch():
            for cid in comptes:
                n += self.db.archiver(jusqua, cid)
        n_ops = pluriel(n, "opération", "opérations")
        QMessageBox.information(
            self, "Archivage terminé",
            f"{n_ops} {accorde(n, 'mise', 'mises')} de côté jusqu'au "
            f"{fmt_date_fr(jusqua)}.")
        self.rafraichir()

    def desarchiver(self):
        comptes = [c for c in self.comptes_coches() if self.db.nb_archivees(c)]
        if not comptes:
            return
        detail = "\n".join(
            f"  • {self.db.nom_compte(c)} : "
            f"{pluriel(self.db.nb_archivees(c), 'opération', 'opérations')}"
            for c in comptes)
        if not confirmer(
                self, "Tout rétablir",
                f"Remettre à la vue toutes les opérations archivées ?\n\n"
                f"{detail}", action="Tout rétablir", action_par_defaut=True):
            return
        n = 0
        with self.db.batch():
            for cid in comptes:
                n += self.db.desarchiver(cid)
        n_ops = pluriel(n, "opération", "opérations")
        QMessageBox.information(self, "Opérations rétablies",
                                f"{n_ops} {accorde(n, 'remise', 'remises')} à la vue.")
        self.rafraichir()


# ─────────────────────────────────────────────────────────────────────────────
# Dialogue d'édition d'une règle
# ─────────────────────────────────────────────────────────────────────────────

class RuleDialog(SaisieProtegee, QDialog):
    """Création / modification d'une règle de catégorisation."""

    def __init__(self, parent=None, rule: Optional[dict] = None,
                 categories: list[str] = None):
        super().__init__(parent)
        self.setWindowTitle("Modifier la règle" if rule else "Nouvelle règle")
        self.rule = rule
        self.setMinimumWidth(420)

        layout = QFormLayout(self)

        self.pattern = QLineEdit()
        self.pattern.setPlaceholderText("Texte que le libellé doit contenir")
        layout.addRow("Motif :", self.pattern)

        # Filtre par montant
        self.use_amount = QCheckBox("🎯 Filtrer par montant exact")
        layout.addRow("", self.use_amount)

        self.amount = MontantSpinBox()
        self.amount.setRange(0.0, 1_000_000.0)
        self.amount.setDecimals(2)
        self.amount.setSuffix(" €")
        self.amount.setEnabled(False)
        layout.addRow("Montant :", self.amount)
        self.use_amount.toggled.connect(self.amount.setEnabled)

        # Sens : ne matcher que les débits, que les crédits, ou les deux.
        self.sens = QComboBox()
        self.sens.addItem("Débit uniquement (dépenses)", "debit")
        self.sens.addItem("Crédit uniquement (entrées, remboursements)", "credit")
        self.sens.addItem("Débit et crédit (les deux)", "")
        layout.addRow("Sens :", self.sens)

        self.cat = QComboBox()
        self.cat.setEditable(True)
        garder_la_frappe(self.cat)
        # La liste reçue vient de `db.categories_proposees()` : elle tient
        # déjà compte des catégories que l'utilisateur a masquées. On n'y
        # rajoute donc plus les 17 d'origine, sans quoi le masquage n'aurait
        # aucun effet ici.
        all_cats = sorted(set(categories)) if categories else sorted(CATEGORIES_DEFAUT)
        self.cat.addItems(all_cats)
        # Case vide au départ : elle proposait la première de la liste
        # (« Abonnements »), et une saisie validée sans y toucher était
        # classée là sans raison (relecture de design du 01/10/2026). Une
        # modification rouvre, plus bas, sur la catégorie enregistrée.
        self.cat.setCurrentIndex(-1)
        # Le champ est libre : rien ne le disait, et les 17 catégories
        # livrées avaient l'air imposées.
        self.cat.setToolTip(
            "Choisissez dans la liste, ou tapez le nom d'une catégorie à "
            "vous (« Animaux », « Vacances »…) : elle sera créée et "
            "proposée ensuite partout, budget compris.")
        layout.addRow("Catégorie :", self.cat)

        self.sous_cat = QLineEdit()
        layout.addRow("Sous-catégorie :", self.sous_cat)

        self.no_overwrite = QCheckBox("🔒 Ne pas remplacer la catégorie si déjà classée")
        layout.addRow("", self.no_overwrite)

        self.lbl_info = QLabel("")
        self.lbl_info.setStyleSheet(f"color:{T['texte_discret']}; font-size:10pt")
        layout.addRow("", self.lbl_info)

        self.btns = boutons_enregistrer_annuler()
        self.btns.accepted.connect(self.accept)
        self.btns.rejected.connect(self.reject)
        layout.addRow(self.btns)

        if rule:
            self.pattern.setText(rule.get("pattern", ""))
            if rule.get("amount") is not None:
                self.use_amount.setChecked(True)
                self.amount.setValue(rule["amount"])
            idx = self.sens.findData(rule.get("sens") or "")
            if idx >= 0:
                self.sens.setCurrentIndex(idx)
            self.cat.setCurrentText(rule.get("categorie", ""))
            self.sous_cat.setText(rule.get("sous_cat", ""))
            self.no_overwrite.setChecked(bool(rule.get("no_overwrite")))
        self._photographier_saisie()

    def values(self) -> dict:
        return {
            "pattern":      self.pattern.text().strip(),
            "amount":       self.amount.value() if self.use_amount.isChecked() else None,
            "sens":         self.sens.currentData(),
            "categorie":    self.cat.currentText().strip(),
            "sous_cat":     self.sous_cat.text().strip(),
            "no_overwrite": 1 if self.no_overwrite.isChecked() else 0,
        }


# ─────────────────────────────────────────────────────────────────────────────
# Dialogue d'opération récurrente
# ─────────────────────────────────────────────────────────────────────────────


class RecurringDialog(SaisieProtegee, QDialog):
    # La liste des sous-catégories se met à jour comme dans TxDialog.
    _update_subcat_list = TxDialog._update_subcat_list

    def __init__(self, parent=None, rec: Optional[dict] = None,
                 categories: list[str] = None, all_tx: list[dict] = None):
        super().__init__(parent)
        self.setWindowTitle("Modifier l'opération récurrente" if rec else "Nouvelle opération récurrente")
        self.setMinimumWidth(440)
        self.all_tx = all_tx or []

        layout = QFormLayout(self)

        self.libelle = QLineEdit()
        # Autocomplétion + pré-remplissage à partir des opérations passées
        lib_counts: dict[str, int] = {}
        for t in self.all_tx:
            lbl = (t.get("libelle") or "").strip()
            if lbl:
                lib_counts[lbl] = lib_counts.get(lbl, 0) + 1
        libelles = sorted(lib_counts, key=lambda l: (-lib_counts[l], l.lower()))
        self._lib_completer = QCompleter(libelles, self)
        self._lib_completer.setCaseSensitivity(Qt.CaseInsensitive)
        self._lib_completer.setFilterMode(Qt.MatchContains)
        self._lib_completer.setCompletionMode(QCompleter.PopupCompletion)
        self._lib_completer.setMaxVisibleItems(12)
        self.libelle.setCompleter(self._lib_completer)
        self._lib_profiles = build_libelle_profiles(self.all_tx)
        self._lib_completer.activated[str].connect(self._apply_libelle_profile)
        layout.addRow("Libellé :", self.libelle)

        sens_row = QHBoxLayout()
        # Mêmes mots que la saisie d'une opération (audit du 04/10/2026).
        self.rb_debit = QRadioButton("Débit (sortie)")
        self.rb_credit = QRadioButton("Crédit (entrée)")
        self.rb_debit.setChecked(True)
        sens_row.addWidget(self.rb_debit); sens_row.addWidget(self.rb_credit); sens_row.addStretch()
        sens_wrap = QWidget(); sens_wrap.setLayout(sens_row)
        layout.addRow("Sens :", sens_wrap)

        self.montant = MontantSpinBox()
        self.montant.setRange(0.0, 1_000_000.0); self.montant.setDecimals(2)
        self.montant.setSuffix(" €")
        layout.addRow("Montant :", self.montant)

        # Type, Catégorie, Sous-catégorie : dans l'ordre de la saisie d'une
        # opération (audit de design du 04/10/2026).
        self.type_combo = QComboBox()
        for typ in TYPES_OPERATION:      # accentué à l'écran, brut en base
            self.type_combo.addItem(type_affiche(typ), typ)
        layout.addRow("Type :", self.type_combo)

        self.cat = QComboBox(); self.cat.setEditable(True)
        garder_la_frappe(self.cat)
        # La liste reçue vient de `db.categories_proposees()` : elle tient
        # déjà compte des catégories que l'utilisateur a masquées. On n'y
        # rajoute donc plus les 17 d'origine, sans quoi le masquage n'aurait
        # aucun effet ici.
        all_cats = sorted(set(categories)) if categories else sorted(CATEGORIES_DEFAUT)
        self.cat.addItems(all_cats)
        # Case vide au départ : elle proposait la première de la liste
        # (« Abonnements »), et une saisie validée sans y toucher était
        # classée là sans raison (relecture de design du 01/10/2026). Une
        # modification rouvre, plus bas, sur la catégorie enregistrée.
        self.cat.setCurrentIndex(-1)
        # Le champ est libre : rien ne le disait, et les 17 catégories
        # livrées avaient l'air imposées.
        self.cat.setToolTip(
            "Choisissez dans la liste, ou tapez le nom d'une catégorie à "
            "vous (« Animaux », « Vacances »…) : elle sera créée et "
            "proposée ensuite partout, budget compris.")
        layout.addRow("Catégorie :", self.cat)

        # Une liste filtrée par la catégorie, texte libre permis, comme dans
        # la saisie d'une opération : c'était ici une simple case.
        self.sous_cat = QComboBox()
        self.sous_cat.setEditable(True)
        garder_la_frappe(self.sous_cat)
        self.sous_cat.lineEdit().setMaxLength(80)
        self.sous_cat.setInsertPolicy(QComboBox.NoInsert)
        self._subcat_by_cat, self._all_subcats = sous_categories_connues(self.all_tx)
        layout.addRow("Sous-catégorie :", self.sous_cat)
        self.cat.currentTextChanged.connect(self._update_subcat_list)
        self._update_subcat_list(self.cat.currentText())

        self.frequency = QComboBox()
        for code, label in FREQUENCIES:
            self.frequency.addItem(label, code)
        layout.addRow("Fréquence :", self.frequency)

        self.day_of_month = QSpinBox()
        self.day_of_month.setRange(1, 31)
        # Le jour sert aussi à l'annuelle (cf. recurring.next_occurrence).
        self.day_of_month.setSuffix(" (sauf hebdomadaire)")
        layout.addRow("Jour du mois :", self.day_of_month)

        self.start_date = QDateEdit(); self.start_date.setCalendarPopup(True)
        calendrier_lisible(self.start_date)
        self.start_date.setDisplayFormat("dd/MM/yyyy")
        self.start_date.setDate(QDate.currentDate())
        layout.addRow("Date de début :", self.start_date)

        if rec is None:
            # Nouvelle récurrence : mensuelle, au jour de la date de début, et
            # ce jour suit la date choisie. La fenêtre proposait
            # « Hebdomadaire » et le jour 1 : une taxe annuelle du 15/10
            # tombait ensuite le 01/10 (audit du 23/09/2026).
            self.frequency.setCurrentIndex(self.frequency.findData("monthly"))
            self.day_of_month.setValue(QDate.currentDate().day())
            self.start_date.dateChanged.connect(
                lambda d: self.day_of_month.setValue(d.day()))

        self.end_date = case_date_de_fin()
        layout.addRow("Date de fin :", self.end_date)

        self.actif = QCheckBox("Actif")
        self.actif.setChecked(True)
        layout.addRow("", self.actif)

        self.btns = boutons_enregistrer_annuler()
        self.btns.accepted.connect(self._validate_and_accept)
        self.btns.rejected.connect(self.reject)
        layout.addRow(self.btns)

        if rec:
            self.libelle.setText(rec.get("libelle", ""))
            m = rec.get("montant", 0)
            self.montant.setValue(abs(m))
            (self.rb_credit if m >= 0 else self.rb_debit).setChecked(True)
            self.cat.setCurrentText(rec.get("categorie", ""))
            self.sous_cat.setCurrentText(rec.get("sous_cat", ""))
            idx = self.type_combo.findData(rec.get("type", ""))
            if idx >= 0: self.type_combo.setCurrentIndex(idx)
            for i in range(self.frequency.count()):
                if self.frequency.itemData(i) == rec.get("frequency"):
                    self.frequency.setCurrentIndex(i); break
            if rec.get("day_of_month"):
                self.day_of_month.setValue(rec["day_of_month"])
            sd = rec.get("start_date")
            if sd:
                self.start_date.setDate(QDate.fromString(sd, "yyyy-MM-dd"))
            ed = rec.get("end_date")
            if ed:
                self.end_date.setDate(QDate.fromString(ed, "yyyy-MM-dd"))
            self.actif.setChecked(bool(rec.get("actif", 1)))
        self._photographier_saisie()

    def _validate_and_accept(self):
        """Libellé obligatoire — vérifié ici pour valoir à l'ajout ET à la
        modification."""
        if not self.libelle.text().strip():
            QMessageBox.warning(self, "Libellé manquant", LIBELLE_RECURRENCE_MANQUANT)
            self.libelle.setFocus()
            return
        self.accept()

    def _apply_libelle_profile(self, libelle: str):
        """Pré-remplit catégorie / sous-catégorie / type (et le montant s'il
        est encore à 0) d'après l'historique du libellé choisi."""
        prof = self._lib_profiles.get((libelle or "").strip())
        if not prof:
            return
        if prof["categorie"]:
            self.cat.setCurrentText(prof["categorie"])
        if prof["sous_cat"]:
            self.sous_cat.setCurrentText(prof["sous_cat"])
        if prof["type"]:
            idx = self.type_combo.findData(prof["type"])
            if idx >= 0:
                self.type_combo.setCurrentIndex(idx)
        if self.montant.value() == 0 and prof["montant"]:
            self.montant.setValue(abs(prof["montant"]))
            (self.rb_credit if prof["montant"] >= 0 else self.rb_debit).setChecked(True)

    def values(self) -> dict:
        m = self.montant.value()
        if self.rb_debit.isChecked(): m = -m
        ed_qdate = self.end_date.date()
        ed_str = ed_qdate.toString("yyyy-MM-dd") if ed_qdate > SANS_DATE_DE_FIN else None
        return {
            "libelle":      self.libelle.text().strip(),
            "montant":      m,
            "categorie":    self.cat.currentText().strip() or "Non classé",
            "sous_cat":     self.sous_cat.currentText().strip(),
            "type":         self.type_combo.currentData(),
            "frequency":    self.frequency.currentData(),
            "day_of_month": self.day_of_month.value(),
            "start_date":   self.start_date.date().toString("yyyy-MM-dd"),
            "end_date":     ed_str,
            "actif":        1 if self.actif.isChecked() else 0,
        }


class CategoriesMasqueesDialog(QDialog):
    """Choisir les catégories à retirer des listes déroulantes.

    Masquer n'efface rien : ni la catégorie, ni la moindre opération. C'est un
    filtre d'affichage, et décocher la case la fait revenir aussitôt.

    Deux cas ne se cochent pas, et la raison est écrite en clair à côté :
    une catégorie **déjà utilisée** (la masquer empêcherait de reclasser les
    opérations qui la portent), et les deux catégories qui font marcher le
    logiciel — « Non classé » et « Transaction exclue ».
    """

    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Catégories proposées")
        self.setMinimumWidth(460)

        layout = QVBoxLayout(self)

        info = QLabel(
            "Décochez les catégories que vous n'utilisez pas : elles "
            "disparaîtront des listes déroulantes.\n\n"
            "Rien n'est supprimé — vous pouvez les rétablir à tout moment."
        )
        info.setWordWrap(True)
        info.setStyleSheet(f"color:{T['texte_secondaire']}; padding:6px; background:{T['info_fond']}; "
                           f"border:1px solid {T['info_cadre']}")
        layout.addWidget(info)

        utilisees = db.categories_utilisees_partout()
        masquees = set(db.categories_masquees())
        # Toutes celles qu'on peut voir : les 17 d'origine et celles que
        # l'utilisateur a créées lui-même.
        toutes = sorted(set(CATEGORIES_DEFAUT) | utilisees)

        self.cases: dict[str, QCheckBox] = {}
        liste = QVBoxLayout()
        for nom in toutes:
            ligne = QHBoxLayout()
            case = QCheckBox(nom)
            motif = ""
            if nom in CATEGORIES_NON_MASQUABLES:
                motif = "nécessaire au fonctionnement"
            elif nom in utilisees:
                n = db.nb_operations_categorie(nom)
                motif = f"utilisée par {pluriel(n, 'opération', 'opérations')}"
            if motif:
                case.setChecked(True)
                case.setEnabled(False)
            else:
                case.setChecked(nom not in masquees)
            ligne.addWidget(case)
            if motif:
                etiquette = QLabel(motif)
                etiquette.setStyleSheet(f"color:{T['texte_secondaire']}; font-style:italic")
                ligne.addWidget(etiquette)
            ligne.addStretch()
            liste.addLayout(ligne)
            self.cases[nom] = case

        zone = QWidget()
        zone.setLayout(liste)
        defilement = QScrollArea()
        defilement.setWidget(zone)
        defilement.setWidgetResizable(True)
        defilement.setMinimumHeight(320)
        layout.addWidget(defilement)

        self.btns = boutons_enregistrer_annuler()
        self.btns.accepted.connect(self.accept)
        self.btns.rejected.connect(self.reject)
        layout.addWidget(self.btns)

    def masquees(self) -> list[str]:
        """Les catégories dont la case a été décochée."""
        return [nom for nom, case in self.cases.items()
                if case.isEnabled() and not case.isChecked()]
