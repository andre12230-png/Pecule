"""Changer de compte garde la période affichée (demande d'un utilisateur du
03-12-2026).

Avant, passer d'un compte à l'autre remettait toujours la barre du haut sur
le mois en cours : pour comparer juin sur deux comptes, il fallait rechoisir
juin à chaque fois. La période est maintenant gardée quand elle existe dans
l'autre compte ; sinon, Pécule revient au mois en cours, comme avant.
Valeurs inventées.
"""
import pytest

from comptesbudget.database import Database


def _op(i, d):
    return {"id": f"op{i}", "date": d, "date_valeur": d, "libelle": "ACHAT",
            "libelle_op": "", "reference": "", "type": "Prelevement",
            "categorie": "Divers", "sous_cat": "", "info": "",
            "montant": -10.0, "pointee": 1}


@pytest.fixture
def fenetre(qapp, tmp_path):
    """Compte A : juin 2026 et mars 2025. Compte B : juin 2026 seulement."""
    from comptesbudget.ui.main_window import MainWindow
    db = Database(str(tmp_path / "c.db"))
    a = db.compte_id
    db.insert_tx(_op(1, "2026-06-10"))
    db.insert_tx(_op(2, "2025-03-10"))
    b = db.add_compte("Second compte", 0.0, "2025-01-01")
    db.set_compte_courant(b)
    db.insert_tx(_op(3, "2026-06-12"))
    db.set_compte_courant(a)
    w = MainWindow(db)
    w.comptes = (a, b)
    return w


def _vers(w, cid):
    w.compte_combo.setCurrentIndex(w.compte_combo.findData(cid))
    assert w.db.compte_id == cid


def test_la_periode_est_gardee_si_elle_existe(fenetre):
    a, b = fenetre.comptes
    fenetre.period_bar.choisir_periode("2026-06")
    _vers(fenetre, b)
    assert fenetre.period_bar.current_period() == "2026-06"
    assert fenetre.bilan_view.period == "2026-06"


def test_une_annee_est_gardee_aussi(fenetre):
    a, b = fenetre.comptes
    fenetre.period_bar.choisir_periode("2026")
    _vers(fenetre, b)
    assert fenetre.period_bar.current_period() == "2026"


def test_sinon_retour_comme_avant(fenetre):
    """Mars 2025 n'existe pas dans le compte B : retour au placement de
    départ (le mois en cours, ou toute la période s'il est vide)."""
    a, b = fenetre.comptes
    fenetre.period_bar.choisir_periode("2025-03")
    _vers(fenetre, b)
    # Le compte B n'a rien ce mois-ci : « Toute la période ».
    assert fenetre.period_bar.current_period() == "all"
