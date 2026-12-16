"""« Enregistrer et nouvelle » garde la date saisie (signalé par un
utilisateur le 03-12-2026).

Il saisissait plusieurs opérations d'un ancien relevé à la suite : chaque
nouvelle fenêtre repartait sur la date du jour, et il devait la corriger à
chaque fois. Dans un enchaînement, la fenêtre suivante reprend maintenant la
date de l'opération qu'on vient d'enregistrer. Un nouveau clic sur
« ➕ Nouvelle » repart, lui, de la date du jour. Valeurs inventées.
"""
from PySide6.QtCore import QDate
from PySide6.QtWidgets import QDialog

from comptesbudget.constants import CATEGORIES_DEFAUT
from comptesbudget.database import Database


def test_la_fenetre_accepte_une_date_proposee(qapp):
    from comptesbudget.ui.dialogs import TxDialog
    dlg = TxDialog(None, None, categories=CATEGORIES_DEFAUT,
                   all_transactions=[], date_proposee="2026-10-15")
    assert dlg.date_edit.date() == QDate(2026, 10, 15)
    assert dlg.date_val.date() == QDate(2026, 10, 15)


def test_sans_date_proposee_la_fenetre_part_d_aujourd_hui(qapp):
    from comptesbudget.ui.dialogs import TxDialog
    dlg = TxDialog(None, None, categories=CATEGORIES_DEFAUT,
                   all_transactions=[])
    assert dlg.date_edit.date() == QDate.currentDate()


def _fausse_fenetre(recues, dates, nb_enchainees):
    """Fausse fenêtre de saisie : note la date proposée qu'elle reçoit et
    enregistre une opération à la date suivante de `dates`."""

    class FausseFenetre:
        def __init__(self, parent, tx, cats, all_tx, modele=None,
                     date_proposee=None, regles=None):
            recues.append(date_proposee)
            self.enchainer = len(recues) < nb_enchainees

        def exec(self):
            self.enregistreur(self.values())
            return QDialog.Accepted

        def values(self):
            d = dates[len(recues) - 1]
            return {"date": d, "date_valeur": d,
                    "libelle": f"OP{len(recues)}", "montant": -10.0,
                    "type": "", "categorie": "Divers", "sous_cat": "",
                    "info": "", "pointee": 0}

    return FausseFenetre


def test_l_enchainement_reprend_la_date_saisie(qapp, tmp_path, monkeypatch):
    from comptesbudget.ui.views import operations as ops_mod
    from comptesbudget.ui.views.operations import OperationsView
    db = Database(str(tmp_path / "e.db"))
    vue = OperationsView(db)
    recues = []
    monkeypatch.setattr(ops_mod, "TxDialog", _fausse_fenetre(
        recues, ["2026-10-15", "2026-10-17", "2026-10-20"], 3))
    vue.add_tx()
    # 1re fenêtre : rien de proposé (date du jour) ; les suivantes reprennent
    # la date de l'opération précédente.
    assert recues == [None, "2026-10-15", "2026-10-17"]
    assert len(db.list_tx()) == 3


def test_un_nouveau_clic_repart_d_aujourd_hui(qapp, tmp_path, monkeypatch):
    from comptesbudget.ui.views import operations as ops_mod
    from comptesbudget.ui.views.operations import OperationsView
    db = Database(str(tmp_path / "e.db"))
    vue = OperationsView(db)
    recues = []
    monkeypatch.setattr(ops_mod, "TxDialog", _fausse_fenetre(
        recues, ["2026-10-15", "2026-10-17"], 0))
    vue.add_tx()          # une saisie, sans enchaîner
    vue.add_tx()          # nouveau clic sur « Nouvelle »
    assert recues == [None, None]
