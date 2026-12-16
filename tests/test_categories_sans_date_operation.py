"""Écran Catégories : la colonne « Date opér. » est masquée (demande de
l'auteur du 16-12-2026).

Le tableau de droite ne garde qu'une date, la date de valeur, sur laquelle
il est trié. Le test a été écrit avant la modification et vu en échec.
"""
from PySide6.QtCore import Qt

from comptesbudget.database import Database


def test_colonne_date_operation_masquee(qapp, tmp_path):
    from comptesbudget.ui.models import TxTableModel
    from comptesbudget.ui.views.categories import CategoriesView
    db = Database(str(tmp_path / "comptes.db"))
    db.insert_tx({"id": "a", "compte_id": db.compte_id, "date": "2026-03-01",
                  "date_valeur": "2026-03-04", "libelle": "Op a",
                  "libelle_op": "", "reference": "", "info": "",
                  "type": "Carte bancaire", "montant": -10.0, "pointee": 0,
                  "categorie": "Shopping", "sous_cat": ""})
    vue = CategoriesView(db)
    vue.refresh()
    vue._show_cat("Shopping", [dict(r) for r in db.list_tx()])
    t = vue.tx_table
    # « Date opér. » masquée…
    assert t.model().headerData(TxTableModel.COL_DATE_OP,
                                Qt.Horizontal) == "Date opér."
    assert t.isColumnHidden(TxTableModel.COL_DATE_OP)
    # … la date de valeur reste visible, et la Catégorie toujours masquée.
    assert not t.isColumnHidden(TxTableModel.COL_DATE_VALEUR)
    assert t.isColumnHidden(4)
    vue.deleteLater()
