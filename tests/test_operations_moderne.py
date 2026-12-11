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


def test_colonne_reunie_assez_large_pour_les_deux(vue):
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
