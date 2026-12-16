"""Essai de design moderne de l'écran Opérations (branche
essai-design-moderne, proposition acceptée par l'auteur le 11-12-2026).

Chaque test a été écrit avant la modification et vu en échec.
"""
import pytest
from PySide6.QtCore import Qt

from comptesbudget.database import Database


@pytest.fixture
def vue(qapp, tmp_path):
    from comptesbudget.ui.views.operations import OperationsView
    db = Database(str(tmp_path / "comptes.db"))
    db.set_solde_initial(1000.0, "2026-01-01")
    base = {"compte_id": db.compte_id, "libelle_op": "", "reference": "",
            "info": "", "type": "Carte bancaire"}
    for id_, m, p, cat, sc in (("a", -10.0, 1, "Logement", "Internet"),
                               ("b", -20.0, 0, "Santé", "Pharmacie"),
                               ("c", 50.0, 1, "Revenus", "")):
        db.insert_tx({**base, "id": id_, "date": "2026-03-01",
                      "date_valeur": "2026-03-01", "montant": m,
                      "pointee": p, "libelle": f"Op {id_}",
                      "categorie": cat, "sous_cat": sc})
    v = OperationsView(db)
    v.period = "all"
    v.setAttribute(Qt.WA_DontShowOnScreen, True)
    v.resize(1000, 600)
    v.show()
    v.reload_from_db()
    qapp.processEvents()
    yield v
    v.deleteLater()


def _ligne(vue, tx_id: str) -> int:
    m = vue.table.model()
    return next(r for r in range(m.rowCount())
                if m.item(r, 0).data(Qt.UserRole) == tx_id)


# ── Catégorie et sous-catégorie dans une seule colonne ──────────────────
def test_categorie_et_sous_categorie_dans_une_seule_colonne(vue):
    from comptesbudget.ui.models import DelegueCategorieReunie
    t = vue.table
    # La colonne Sous-catégorie est masquée…
    assert t.isColumnHidden(5)
    # … et la colonne Catégorie montre les deux : « Logement › Internet ».
    delegue = t.itemDelegateForColumn(4)
    assert isinstance(delegue, DelegueCategorieReunie)
    m = t.model()
    assert delegue.texte_complet(m.index(_ligne(vue, "a"), 4)) == "Logement › Internet"
    # Sans sous-catégorie, la catégorie seule, sans flèche qui pend.
    assert delegue.texte_complet(m.index(_ligne(vue, "c"), 4)) == "Revenus"


def test_colonne_reunie_assez_large_pour_les_deux(vue, qapp):
    # Avec de la place : à l'étroit, la colonne cède désormais au Libellé
    # (contrôle du 16-12-2026, tests/test_defauts_moyens_16_12.py), et les
    # polices des tests sont presque deux fois plus larges que les vraies.
    vue.resize(2000, 600)
    for _ in range(3):
        qapp.processEvents()
    t = vue.table
    largeur = t.fontMetrics().horizontalAdvance("Logement › Internet")
    assert t.columnWidth(4) >= largeur
    # Le dessin passe sans erreur (pastille, texte, sous-catégorie grise).
    assert not t.viewport().grab().isNull()


def test_la_colonne_reunie_rend_de_la_place_au_libelle(vue):
    """Sans dépendre des polices : les colonnes autres que le Libellé
    prennent moins de place réunies que séparées, la différence revient au
    Libellé. (Avec les vraies polices, à la largeur minimale de la fenêtre :
    36 px pour le Libellé avant, 115 px après.)"""
    from comptesbudget.ui.models import ajuster_colonnes_texte
    t = vue.table
    h = t.horizontalHeader()

    def autres():
        return sum(h.sectionSize(c) for c in range(h.count())
                   if c != 3 and not t.isColumnHidden(c))

    reunies = autres()
    # Même tableau, colonnes séparées comme avant l'essai.
    t.setItemDelegateForColumn(4, None)
    t.setColumnHidden(5, False)
    ajuster_colonnes_texte(t)
    separees = autres()
    assert reunies < separees


def test_la_sous_categorie_se_lit_au_survol(vue):
    """Le texte trop long est coupé par « … » : l'infobulle le donne en
    entier."""
    t = vue.table
    delegue = t.itemDelegateForColumn(4)
    index = t.model().index(_ligne(vue, "b"), 4)
    assert delegue.infobulle(index) == "Santé › Pharmacie"


def test_les_autres_listes_gardent_leurs_deux_colonnes(qapp, tmp_path):
    """La Recherche globale et le panneau des Catégories ne changent pas :
    seul l'onglet Opérations réunit les deux colonnes (essai limité)."""
    from comptesbudget.ui.models import TxTableModel, colonnes_des_operations
    from PySide6.QtWidgets import QTableView
    t = QTableView()
    t.setModel(TxTableModel())
    colonnes_des_operations(t)
    assert not t.isColumnHidden(5)


# ── La carte blanche ────────────────────────────────────────────────────
def _rayons(feuille: str, objet: str) -> list[str]:
    """Les border-radius de la règle « QFrame#<objet> { … } »."""
    import re
    regle = re.search(r"QFrame#%s\s*\{([^}]*)\}" % objet, feuille)
    assert regle, f"pas de règle QFrame#{objet}"
    return re.findall(r"border-radius:\s*(\d+)px", regle.group(1))


def test_tableau_et_totaux_dans_une_carte_blanche(vue):
    from PySide6.QtWidgets import QFrame
    from comptesbudget.theme import T
    carte = vue.findChild(QFrame, "carteOperations")
    assert carte is not None, "pas de carte autour du tableau"
    # Le tableau et les totaux du bas sont dans la carte.
    assert vue.table.parentWidget() is carte
    assert vue.recap.parentWidget() is carte
    feuille = carte.styleSheet()
    assert _rayons(feuille, "carteOperations") == ["12"]
    assert T["moderne_carte"] in feuille and T["moderne_bord"] in feuille
    # Fond gris pâle derrière la carte, comme le Bilan.
    assert T["moderne_fond"] in vue.styleSheet()
    # Pas de quadrillage dans le tableau.
    assert not vue.table.showGrid()


# ── La recherche sur toute la largeur ───────────────────────────────────
def test_recherche_sur_toute_la_largeur(vue, qapp):
    """La recherche a sa ligne à elle et s'étire avec la fenêtre (elle
    avait 260 px fixes, au milieu des filtres)."""
    s = vue.search
    assert s.maximumWidth() > 10000, "largeur encore fixée"
    for _ in range(3):
        qapp.processEvents()
    assert s.width() > vue.width() * 0.6
    # « Dans : » reste juste à côté, sur la même ligne.
    assert abs(vue.champ_recherche.mapTo(vue, vue.champ_recherche.rect().center()).y()
               - s.mapTo(vue, s.rect().center()).y()) < 10


def test_loupe_dans_la_case_de_recherche(vue, qapp):
    """Signalé par l'auteur le 11-12-2026 : la maquette montrait une petite
    loupe au début de la case de recherche, le code ne l'avait pas."""
    from PySide6.QtGui import QColor
    from comptesbudget.theme import T
    s = vue.search
    assert vue.loupe in s.actions()
    assert not vue.loupe.icon().isNull()
    # La loupe est dessinée dans la couleur discrète du thème.
    image = vue.loupe.icon().pixmap(16, 16).toImage()
    couleurs = {QColor(image.pixel(x, y)).name()
                for x in range(image.width()) for y in range(image.height())
                if QColor.fromRgba(image.pixel(x, y)).alpha() == 255}
    assert QColor(T["moderne_discret"]).name() in couleurs
    # Elle est posée au début de la case : le texte commence après elle.
    qapp.processEvents()
    image_case = s.grab().toImage()
    gauche = [x for x in range(40) for y in range(image_case.height())
              if QColor(image_case.pixel(x, y)).name()
              == QColor(T["moderne_discret"]).name()]
    assert gauche, "aucune loupe visible au début de la case"


# ── Sens et Pointage en un clic ─────────────────────────────────────────
def test_sens_et_pointage_en_un_clic(vue):
    from comptesbudget.ui.segments import BoutonsSegmentes
    assert isinstance(vue.type_filter, BoutonsSegmentes)
    assert isinstance(vue.pt_filter, BoutonsSegmentes)
    sens = vue.type_filter.boutons()
    assert [b.text() for b in sens] == ["Tous", "Débit", "Crédit"]
    assert [b.text() for b in vue.pt_filter.boutons()] == [
        "Toutes", "Non pointées", "Pointées", "Échéances prévues"]
    # Un clic sur « Débit » : les dépenses seulement.
    sens[1].click()
    assert vue.type_filter.currentText() == "Débit"
    assert {t["id"] for t in vue.filtered} == {"a", "b"}
    # Un clic sur « Non pointées » : un seul bouton coché à la fois.
    vue.pt_filter.boutons()[1].click()
    assert {t["id"] for t in vue.filtered} == {"b"}
    assert [b.isChecked() for b in vue.pt_filter.boutons()] == [
        False, True, False, False]


def test_boutons_segmentes_se_pilotent_comme_une_liste(qapp):
    """Le reste du code (impression, tests, période) lit et pose le choix
    comme dans une liste déroulante : currentText, setCurrentText…"""
    from comptesbudget.ui.segments import BoutonsSegmentes
    b = BoutonsSegmentes()
    b.addItems(["Tous", "Débit", "Crédit"])
    recus = []
    b.currentTextChanged.connect(recus.append)
    assert b.currentText() == "Tous" and b.count() == 3
    b.setCurrentText("Crédit")
    assert b.currentText() == "Crédit" and b.boutons()[2].isChecked()
    assert recus == ["Crédit"]
    b.setCurrentText("Crédit")          # même choix : pas de second signal
    assert recus == ["Crédit"]
    b.setCurrentText("Inconnu")         # choix absent : rien ne change
    assert b.currentText() == "Crédit"
    assert b.findText("Débit") == 1 and b.itemText(0) == "Tous"


def test_sous_categorie_jamais_en_gras(vue):
    """Opération ventilée : l'étiquette « ✂ 2 catégories » est en gras ; la
    sous-catégorie qui la suit ne l'est pas (vue sur l'aperçu du 11-12-2026 :
    en gras, elle prenait trop de place et se faisait couper)."""
    from PySide6.QtWidgets import QStyleOptionViewItem
    vue.db.enregistrer_parts("b", [
        {"categorie": "Santé", "sous_cat": "Pharmacie", "montant": -15.0,
         "note": "x"},
        {"categorie": "Maison", "sous_cat": "", "montant": -5.0, "note": "y"}])
    vue.reload_from_db()
    t = vue.table
    delegue = t.itemDelegateForColumn(4)
    index = t.model().index(_ligne(vue, "b"), 4)
    option = QStyleOptionViewItem()
    delegue.initStyleOption(option, index)
    assert option.font.bold()                      # l'étiquette, en gras
    assert not delegue.police_sous_categorie(option).bold()


# ── Titre de la fenêtre ─────────────────────────────────────────────────
def test_le_titre_ne_parle_plus_d_essai(qapp, tmp_path):
    """L'essai moderne avait « (essai moderne) » dans son titre. Devenu la
    version normale (décision de l'auteur du 13-12-2026), le titre redevient
    « Pécule — vX.Y.Z », sans mention d'essai."""
    from comptesbudget.constants import APP_VERSION
    from comptesbudget.ui.main_window import MainWindow
    db = Database(str(tmp_path / "titre.db"))
    db.set_setting("initial_balance", "0")
    fenetre = MainWindow(db)
    assert fenetre.windowTitle() == f"Pécule — v{APP_VERSION}"
    assert "essai" not in fenetre.windowTitle()
    fenetre.deleteLater()


def test_colonne_reunie_aussi_large_que_les_deux_d_avant(vue):
    """Vu avec les vraies données sur grand écran (11-12-2026) : plafonnée à
    40 caractères, la colonne réunie coupait « Internet et téléphone » alors
    que le Libellé avait de la place en trop. Elle a droit au moins à ce
    qu'avaient Catégorie et Sous-catégorie ensemble."""
    from comptesbudget.ui.models import (
        PLAFOND_CATEGORIE_REUNIE, PLAFONDS_PAR_COLONNE)
    assert PLAFOND_CATEGORIE_REUNIE >= PLAFONDS_PAR_COLONNE[4] + PLAFONDS_PAR_COLONNE[5]


def test_filtres_sur_une_seule_ligne_a_1280_px(vue, qapp):
    """Vu le 11-12-2026 : à 1280 px de large, « Pointage » passait seul sur
    une deuxième ligne de filtres. Le bouton de période monte sur la ligne
    de la recherche (place libre), et les quatre filtres tiennent sur une
    ligne. Largeur de l'onglet à 1280 px (1064 px) agrandie de 1,56 : les
    polices des tests sont plus larges (voir test_audit_design_suite)."""
    vue.resize(int(1064 * 1.56), 700)
    vue.show()
    for _ in range(5):
        qapp.processEvents()

    def y(w):
        return w.mapTo(vue, w.rect().topLeft()).y()

    assert y(vue.btn_periode) == y(vue.champ_recherche) or \
        abs(y(vue.btn_periode) - y(vue.search)) < vue.search.height()
    lignes = {y(vue.cat_filter), y(vue.optype_filter),
              y(vue.type_filter), y(vue.pt_filter)}
    assert max(lignes) - min(lignes) < vue.pt_filter.height(), lignes


def test_parts_depliees_sur_fond_gris_pale(vue):
    """Les parts dépliées d'une opération ventilée gardaient le fond ivoire
    de l'ancien design, seule tache beige dans la carte blanche. Elles
    prennent le gris pâle de la version moderne (piste des boutons)."""
    from comptesbudget.theme import T
    from comptesbudget.ui.models import PART_ROLE
    vue.db.enregistrer_parts("b", [
        {"categorie": "Santé", "sous_cat": "Pharmacie", "montant": -15.0,
         "note": "x"},
        {"categorie": "Maison", "sous_cat": "", "montant": -5.0, "note": "y"}])
    vue.reload_from_db()
    vue.model.basculer_depli("b")
    vue.reload_from_db()
    m = vue.table.model()
    parts = [r for r in range(m.rowCount())
             if m.index(r, 0).data(PART_ROLE)]
    assert len(parts) == 2
    for r in parts:
        fond = m.index(r, 3).data(Qt.BackgroundRole)
        assert fond.color().name().upper() == T["moderne_piste"].upper()
