"""Les six défauts moyens du contrôle à la main du 16-12-2026 (n° 6 à 11 du
rapport), chacun reproduit par un test écrit avant la correction et vu en
échec.
"""
import pytest
from PySide6.QtCore import Qt

from comptesbudget.database import Database


def _base(db):
    return {"compte_id": db.compte_id, "libelle_op": "", "reference": "",
            "info": "", "type": "Carte bancaire", "pointee": 0,
            "sous_cat": ""}


@pytest.fixture
def db(tmp_path):
    d = Database(str(tmp_path / "comptes.db"))
    d.set_solde_initial(1000.0, "2026-01-01")
    return d


# ── 6. Colonne Libellé écrasée par la colonne Catégorie ────────────────

@pytest.fixture
def vue_ops(qapp, db):
    from comptesbudget.ui.views.operations import OperationsView
    for i in range(4):
        db.insert_tx({**_base(db), "id": f"o{i}", "date": "2026-03-0" + str(i + 1),
                      "date_valeur": "2026-03-0" + str(i + 1), "montant": -12.5,
                      "libelle": "Bouygues Telecom abonnement fibre et mobile",
                      "categorie": "Logement - maison",
                      "sous_cat": "Internet et téléphone fixe"})
    v = OperationsView(db)
    v.period = "all"
    v.setAttribute(Qt.WA_DontShowOnScreen, True)
    v.resize(2400, 700)
    v.show()
    v.reload_from_db()
    for _ in range(3):
        qapp.processEvents()
    yield v
    v.deleteLater()


def _largeurs(vue):
    t = vue.table
    car = t.fontMetrics().averageCharWidth()
    voulu_libelle = t.sizeHintForColumn(3)
    return t, car, voulu_libelle


def test_au_large_la_categorie_garde_toute_sa_place(vue_ops):
    """Avec de la place, rien ne change : la catégorie et sa sous-catégorie
    se lisent en entier."""
    t = vue_ops.table
    texte = "Logement - maison › Internet et téléphone fixe"
    assert t.columnWidth(4) >= t.fontMetrics().horizontalAdvance(texte)


def test_a_l_etroit_le_libelle_n_est_plus_ecrase(vue_ops, qapp):
    """Vu en demi-écran et en texte « Très grande » : « Bouygues … » alors que
    la Catégorie gardait toute sa place. À l'étroit, la Catégorie cède
    d'abord, jusqu'à ce que le Libellé ait de quoi se lire."""
    from comptesbudget.ui.models import LIBELLE_PLANCHER, PLANCHER_COLONNE_TEXTE
    t, car, voulu_libelle = _largeurs(vue_ops)
    h = t.horizontalHeader()
    # Largeur où tout tient si la Catégorie descend à son plancher, mais pas
    # si elle garde toute sa largeur.
    fixes = sum(h.sectionSize(c) for c in range(h.count())
                if c not in (3, 4, 6) and not t.isColumnHidden(c))
    type_ = t.columnWidth(6)
    cible_libelle = min(voulu_libelle, car * LIBELLE_PLANCHER)
    plancher_cat = car * PLANCHER_COLONNE_TEXTE
    largeur = fixes + type_ + cible_libelle + plancher_cat + 60
    assert t.columnWidth(4) > plancher_cat + 60  # le cas est bien serré
    vue_ops.resize(largeur + (vue_ops.width() - t.viewport().width()), 700)
    for _ in range(4):
        qapp.processEvents()
    # Le tableau tient dans sa largeur (charte, § 5)…
    assert h.length() <= t.viewport().width() + 1, (
        f"{h.length()} px de colonnes pour {t.viewport().width()} px")
    # … et le Libellé a de quoi se lire.
    assert t.columnWidth(3) >= cible_libelle - 2, (
        f"Libellé {t.columnWidth(3)} px, Catégorie {t.columnWidth(4)} px")
    # Et la Catégorie ne disparaît pas pour autant.
    assert t.columnWidth(4) >= plancher_cat - 1


def test_libelle_coupe_la_categorie_ne_le_depasse_pas(vue_ops, qapp):
    """Vu en image à 1064 px (demi-écran, vraies polices) : le Libellé avait
    ses 30 caractères mais restait coupé (« Opérateur Télécom … ») pendant
    que la Catégorie gardait près de 300 px. Tant que le Libellé est coupé,
    la Catégorie ne prend pas plus de place que lui."""
    from comptesbudget.ui.models import LIBELLE_PLANCHER
    t, car, voulu_libelle = _largeurs(vue_ops)
    h = t.horizontalHeader()
    fixes = sum(h.sectionSize(c) for c in range(h.count())
                if c not in (3, 4, 6) and not t.isColumnHidden(c))
    cat_pleine = t.columnWidth(4)
    largeur = fixes + t.columnWidth(6) + cat_pleine + car * LIBELLE_PLANCHER + 40
    assert largeur < fixes + t.columnWidth(6) + cat_pleine + voulu_libelle
    vue_ops.resize(largeur + (vue_ops.width() - t.viewport().width()), 700)
    for _ in range(4):
        qapp.processEvents()
    assert h.length() <= t.viewport().width() + 1
    assert t.columnWidth(4) <= t.columnWidth(3) + 1, (
        f"Catégorie {t.columnWidth(4)} px, Libellé {t.columnWidth(3)} px")


def test_en_s_elargissant_la_categorie_reprend_sa_place(vue_ops, qapp):
    t = vue_ops.table
    large = t.columnWidth(4)
    vue_ops.resize(900, 700)
    for _ in range(3):
        qapp.processEvents()
    vue_ops.resize(2400, 700)
    for _ in range(3):
        qapp.processEvents()
    assert t.columnWidth(4) == large


# ── 7. Sous-catégorie proposée à la saisie ─────────────────────────────

def _op(libelle, date, cat, sous_cat, montant=-30.0):
    return {"libelle": libelle, "date": date, "categorie": cat,
            "sous_cat": sous_cat, "montant": montant, "type": "Carte bancaire"}


def test_profil_prend_la_sous_categorie_la_plus_recente():
    """Trois fois « Supermarché » l'an passé, puis « Drive » depuis :
    c'est « Drive » qu'on attend, pas la plus fréquente de l'historique."""
    from comptesbudget.labels import build_libelle_profiles
    txs = [_op("Carrefour", "2025-01-10", "Courses", "Supermarché"),
           _op("Carrefour", "2025-02-10", "Courses", "Supermarché"),
           _op("Carrefour", "2025-03-10", "Courses", "Supermarché"),
           _op("Carrefour", "2026-06-10", "Courses", "Drive")]
    assert build_libelle_profiles(txs)["Carrefour"]["sous_cat"] == "Drive"


def test_profil_sous_categorie_de_la_categorie_retenue():
    """La sous-catégorie vient d'une opération de la catégorie proposée :
    jamais une sous-catégorie d'une autre catégorie."""
    from comptesbudget.labels import build_libelle_profiles
    txs = [_op("Amazon", "2026-01-10", "Shopping", "Livres"),
           _op("Amazon", "2026-02-10", "Shopping", "Livres"),
           _op("Amazon", "2026-06-10", "Loisirs", "Jeux")]
    prof = build_libelle_profiles(txs)["Amazon"]
    assert prof["categorie"] == "Shopping"
    assert prof["sous_cat"] == "Livres"


def test_la_regle_auto_passe_avant_l_historique(qapp):
    """Une règle auto dit le classement voulu aujourd'hui : elle passe avant
    ce que disait l'historique."""
    from comptesbudget.ui.dialogs import TxDialog
    txs = [_op("Carrefour", "2026-01-10", "Courses", "Supermarché"),
           _op("Carrefour", "2026-02-10", "Courses", "Supermarché")]
    regles = [{"pattern": "carrefour", "amount": None, "sens": "",
               "categorie": "Courses", "sous_cat": "Hypermarché",
               "no_overwrite": 0}]
    dlg = TxDialog(None, None, ["Courses", "Shopping"], txs, regles=regles)
    dlg._apply_libelle_profile("Carrefour")
    assert dlg.cat.currentText() == "Courses"
    assert dlg.sous_cat.currentText() == "Hypermarché"
    dlg.deleteLater()


def test_regle_sans_sous_categorie_garde_celle_de_l_historique(qapp):
    from comptesbudget.ui.dialogs import TxDialog
    txs = [_op("Carrefour", "2026-01-10", "Courses", "Supermarché")]
    regles = [{"pattern": "carrefour", "amount": None, "sens": "",
               "categorie": "Courses", "sous_cat": "", "no_overwrite": 0}]
    dlg = TxDialog(None, None, ["Courses"], txs, regles=regles)
    dlg._apply_libelle_profile("Carrefour")
    assert dlg.sous_cat.currentText() == "Supermarché"
    dlg.deleteLater()


def test_la_saisie_d_une_operation_recoit_les_regles(qapp, db, monkeypatch):
    """L'écran Opérations donne les règles auto à la fenêtre de saisie."""
    from comptesbudget.ui.views import operations
    db.insert_rule({"id": "r1", "created_at": "2026-01-01T00:00:00",
                    "pattern": "carrefour", "amount": None,
                    "categorie": "Courses", "sous_cat": "Drive",
                    "no_overwrite": 0})
    recu = {}

    class Espion:
        def __init__(self, *args, **kwargs):
            recu.update(kwargs)
            raise RuntimeError("arrêt du test")

    monkeypatch.setattr(operations, "TxDialog", Espion)
    vue = operations.OperationsView(db)
    with pytest.raises(RuntimeError):
        vue.add_tx()
    assert [r["pattern"] for r in recu.get("regles") or []] == ["carrefour"]
    vue.deleteLater()


# ── 8. Plus grosses dépenses : une ligne regroupée, plusieurs catégories ─

def _dep(id_, montant, libelle, cat):
    return {"id": id_, "date": "2026-03-05", "libelle": libelle,
            "montant": montant, "categorie": cat, "sous_cat": ""}


def test_ligne_regroupee_dit_toutes_ses_categories():
    from comptesbudget.utils import plus_grosses_depenses
    top = plus_grosses_depenses([_dep("a", -80.0, "Amazon", "Shopping"),
                                 _dep("b", -20.0, "Amazon", "Loisirs"),
                                 _dep("c", -50.0, "Loyer", "Logement")])
    amazon = next(d for d in top if d["libelle"] == "Amazon")
    assert amazon["categorie"] == "Shopping, Loisirs"
    assert amazon["categories"] == ["Shopping", "Loisirs"]
    loyer = next(d for d in top if d["libelle"] == "Loyer")
    assert loyer["categorie"] == "Logement"


def test_ligne_regroupee_beaucoup_de_categories():
    from comptesbudget.utils import plus_grosses_depenses
    deps = [_dep(str(i), -10.0 * (i + 1), "Marché", cat)
            for i, cat in enumerate(["Courses", "Loisirs", "Cadeaux", "Santé"])]
    d = plus_grosses_depenses(deps)[0]
    assert d["categorie"] == "Santé, Cadeaux et 2 autres"


def _amazon_deux_categories(db):
    base = _base(db)
    for id_, m, cat in (("a", -80.0, "Shopping"), ("b", -20.0, "Loisirs")):
        db.insert_tx({**base, "id": id_, "date": "2026-03-05",
                      "date_valeur": "2026-03-05", "montant": m,
                      "libelle": "Amazon", "categorie": cat})


def test_rapport_du_mois_ecrit_les_categories_du_groupe(qapp, db):
    from comptesbudget.ui.report import build_monthly_report_html
    _amazon_deux_categories(db)
    html = build_monthly_report_html(db, "2026-03")
    assert "Shopping, Loisirs" in html


def test_bilan_pastille_neutre_pour_une_ligne_melangee(qapp, db):
    """Dans le Bilan, la pastille d'une ligne mélangée n'emprunte plus la
    couleur d'une seule de ses catégories."""
    from comptesbudget.theme import T
    from comptesbudget.ui.views.bilan import BilanView
    _amazon_deux_categories(db)
    vue = BilanView(db)
    recues = []
    vue.list_top.set_items = lambda items: recues.extend(items)
    vue.period = "all"
    vue.refresh()
    couleurs = [it[2] for it in recues if it[0] == "Amazon"]
    assert couleurs == [T["moderne_discret"]]
    vue.deleteLater()


# ── 9. Chercher les doublons : rien de coché d'avance ──────────────────

def test_doublons_rien_n_est_coche_d_avance(qapp):
    """Deux dépenses identiques le même jour peuvent être légitimes : c'est
    à l'utilisateur de cocher ce qu'il veut supprimer."""
    from comptesbudget.ui.assistants import DuplicatesDialog
    dups = [{"id": "x", "date": "2026-03-05", "libelle": "Boulangerie",
             "montant": -2.4, "categorie": "Courses"},
            {"id": "y", "date": "2026-03-06", "libelle": "Péage",
             "montant": -3.1, "categorie": "Transports"}]
    dlg = DuplicatesDialog(None, dups)
    assert dlg.selected() == []
    assert "0 à supprimer" in dlg.lbl_summary.text()
    dlg._set_all(True)
    assert dlg.selected() == ["x", "y"]
    dlg.deleteLater()


# ── 10. Clic droit : « Pointer » sur une opération déjà pointée ─────────

@pytest.fixture
def vue_pointage(qapp, db):
    from comptesbudget.ui.views.operations import OperationsView
    for id_, p in (("p", 1), ("n", 0)):
        db.insert_tx({**_base(db), "id": id_, "date": "2026-03-05",
                      "date_valeur": "2026-03-05", "montant": -5.0,
                      "libelle": f"Op {id_}", "categorie": "Courses",
                      "pointee": p})
    v = OperationsView(db)
    v.period = "all"
    v.reload_from_db()
    yield v
    v.deleteLater()


def _selectionner(vue, ids):
    from PySide6.QtCore import QItemSelectionModel
    t = vue.table
    t.clearSelection()
    m = t.model()
    for r in range(m.rowCount()):
        if m.index(r, 0).data(Qt.UserRole) in ids:
            t.selectionModel().select(
                m.index(r, 0),
                QItemSelectionModel.Select | QItemSelectionModel.Rows)


def _intitules(vue):
    return [a.text() for a in vue._construire_menu().actions()]


def test_menu_operation_pointee_ne_propose_que_depointer(vue_pointage):
    _selectionner(vue_pointage, {"p"})
    textes = _intitules(vue_pointage)
    assert not any("Pointer cette" in t for t in textes)
    assert any("Dépointer cette opération" in t for t in textes)


def test_menu_operation_non_pointee_ne_propose_que_pointer(vue_pointage):
    _selectionner(vue_pointage, {"n"})
    textes = _intitules(vue_pointage)
    assert any("Pointer cette opération" in t for t in textes)
    assert not any("Dépointer" in t for t in textes)


def test_menu_selection_melangee_propose_les_deux(vue_pointage):
    _selectionner(vue_pointage, {"p", "n"})
    textes = _intitules(vue_pointage)
    assert any("Pointer ces 2 opérations" in t for t in textes)
    assert any("Dépointer ces 2 opérations" in t for t in textes)


# ── 11. Restes de l'ancienne allure (crème et brun) ─────────────────────

ANCIENS_FONDS = {"#ECE9D8", "#1C1B18", "#302F2B", "#2B2A26", "#2A2925",
                 "#F5F5F0"}


@pytest.mark.parametrize("nom", ["clair", "sombre"])
def test_palette_de_qt_aux_teintes_modernes(qapp, nom):
    """Menus, listes de suggestion, boutons ordinaires : tout ce qui n'a pas
    de style à lui prend la palette de Qt. Elle gardait le crème et le brun
    de l'ancienne allure."""
    from PySide6.QtGui import QPalette
    from comptesbudget.app import palette_pour
    from comptesbudget.theme import THEMES
    t = THEMES[nom]
    pal = palette_pour(t)
    assert pal.color(QPalette.Window).name().upper() == t["moderne_fond"]
    assert pal.color(QPalette.Base).name().upper() == t["moderne_carte"]
    assert pal.color(QPalette.Button).name().upper() == t["moderne_carte"]
    assert pal.color(QPalette.AlternateBase).name().upper() == t["moderne_fond"]
    for role in (QPalette.Window, QPalette.Base, QPalette.Button,
                 QPalette.AlternateBase, QPalette.Light, QPalette.Midlight,
                 QPalette.Mid, QPalette.Dark):
        assert pal.color(role).name().upper() not in ANCIENS_FONDS


@pytest.mark.parametrize("nom", ["clair", "sombre"])
def test_menus_aux_couleurs_des_cartes(qapp, nom):
    """Un menu (clic droit, listes du bandeau) : fond des cartes, trait fin,
    ligne survolée au bleuté de l'écran ouvert."""
    from PySide6.QtWidgets import QMenu
    from comptesbudget import theme
    from comptesbudget.app import appliquer_theme
    theme.choisir_theme(nom)
    appliquer_theme(qapp)
    menu = QMenu()
    menu.addAction("Premier choix")
    menu.addAction("Second choix")
    menu.adjustSize()
    image = menu.grab().toImage()
    milieu = image.pixelColor(image.width() - 6, image.height() // 2)
    assert milieu.name().upper() == theme.T["moderne_carte"]
    feuille = qapp.styleSheet()
    assert "QMenu::item:selected" in feuille
    assert theme.T["moderne_choisi_fond"] in feuille
    menu.deleteLater()


@pytest.mark.parametrize("nom", ["clair", "sombre"])
def test_liste_de_suggestion_aux_couleurs_des_cartes(qapp, nom):
    """La liste qui propose un libellé connu pendant la saisie."""
    from comptesbudget import theme
    from comptesbudget.app import appliquer_theme
    from comptesbudget.ui.dialogs import TxDialog
    theme.choisir_theme(nom)
    appliquer_theme(qapp)
    dlg = TxDialog(None, None, ["Courses"],
                   [_op("Carrefour", "2026-01-10", "Courses", "")])
    liste = dlg.libelle.completer().popup()
    assert liste.objectName() == "listeSuggestion"
    assert "QListView#listeSuggestion" in qapp.styleSheet()
    dlg.deleteLater()


def test_barre_annuler_la_suppression_aux_formes_modernes(qapp, db):
    """La barre « Annuler la suppression » : coins de 8 px, bouton blanc à
    trait fin comme les autres boutons secondaires."""
    from comptesbudget.theme import T
    from comptesbudget.ui.views.operations import OperationsView
    vue = OperationsView(db)
    feuille = vue.bandeau_annuler.styleSheet()
    assert "border-radius:8px" in feuille.replace(" ", "")
    assert "QPushButton" in feuille and T["moderne_carte"] in feuille
    vue.deleteLater()
