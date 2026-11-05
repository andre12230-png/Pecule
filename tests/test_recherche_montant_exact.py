"""Recherche d'un montant exact (demande de l'auteur, 05-11-2026).

Chercher « 1,03 € » trouvait aussi une opération de 151,03 € : la saisie
était cherchée n'importe où dans le texte, et « 151,03 » contient « 1,03 ».
Désormais, un mot qui a la forme d'un montant avec ses centimes (« 1,03 »,
« 1.03 ») ne trouve que les opérations de ce montant exact (au signe près),
ou les libellés et notes qui contiennent ce texte. Un nombre sans centimes
(« 151 ») et les mots cherchent comme avant.
Données inventées.
"""
from comptesbudget.recherche import correspond, mots_cherches


def _tx(**kw):
    base = {
        "id": "x", "date": "2026-06-01", "libelle": "OP", "libelle_op": "OP",
        "reference": "", "type": "", "categorie": "Non classé",
        "sous_cat": "", "info": "", "montant": -10.0,
    }
    base.update(kw)
    return base


FRAIS = _tx(libelle="FRAIS", montant=-1.03)
COURSES = _tx(libelle="SUPERMARCHE", montant=-151.03)
CREDIT = _tx(libelle="REMBOURSEMENT", montant=1.03)


def _trouve(saisie, t, champ="tout", globale=True):
    return correspond(t, mots_cherches(saisie), champ, globale)


def test_montant_avec_centimes_exact():
    assert _trouve("1,03", FRAIS)
    assert not _trouve("1,03", COURSES)


def test_avec_euro_et_signe_comme_a_l_ecran():
    assert _trouve("1,03 €", FRAIS)
    assert _trouve("-1,03 €", FRAIS)
    assert not _trouve("1,03€", COURSES)
    assert not _trouve("-1,03 €", COURSES)


def test_point_decimal_accepte():
    assert _trouve("1.03", FRAIS)
    assert not _trouve("1.03", COURSES)


def test_credit_du_meme_montant_trouve():
    """Les montants sont cherchés en valeur absolue, comme avant."""
    assert _trouve("1,03", CREDIT)


def test_le_grand_montant_se_trouve_toujours():
    assert _trouve("151,03", COURSES)
    assert not _trouve("151,03", FRAIS)


def test_nombre_sans_centimes_cherche_comme_avant():
    assert _trouve("151", COURSES)
    assert _trouve("1", FRAIS)


def test_montant_ecrit_dans_le_libelle_ou_la_note():
    """Un montant écrit en toutes lettres dans le libellé ou la note se
    trouve toujours, même s'il n'est pas celui de l'opération."""
    note = _tx(libelle="CHEQUE", info="reste 1,03 a payer", montant=-20.0)
    assert _trouve("1,03", note)
    lib = _tx(libelle="AVOIR 151,03", montant=-20.0)
    assert _trouve("151,03", lib)
    assert not _trouve("1,03", _tx(libelle="CHEQUE", montant=-20.0))


def test_montant_et_mot_ensemble():
    assert _trouve("frais 1,03", FRAIS)
    assert not _trouve("supermarche 1,03", COURSES)


def test_onglet_operations_aussi():
    """L'onglet Opérations (globale=False) suit la même règle."""
    assert correspond(FRAIS, mots_cherches("1,03"), "tout", False)
    assert not correspond(COURSES, mots_cherches("1,03"), "tout", False)


# ── Dans les vraies fenêtres ────────────────────────────────────────────────
# Les tests ci-dessus ne vérifiaient que la fonction commune. La Recherche
# globale faisait son propre filtrage et ne l'appelait pas : installée en
# 1.42.10, la correction n'y changeait rien (constaté par l'auteur le
# 05-11-2026). Ces tests tapent la saisie dans les fenêtres elles-mêmes.

import pytest  # noqa: E402

from comptesbudget.database import Database  # noqa: E402


def _ligne(id_, libelle, montant):
    return {"id": id_, "date": "2026-06-01", "date_valeur": "2026-06-01",
            "libelle": libelle, "libelle_op": libelle, "reference": "",
            "type": "", "categorie": "Non classé", "sous_cat": "", "info": "",
            "montant": montant, "pointee": 0}


@pytest.fixture
def db(tmp_path):
    d = Database(str(tmp_path / "m.db"))
    d.insert_tx(_ligne("frais", "FRAIS", -1.03))
    d.insert_tx(_ligne("courses", "SUPERMARCHE", -151.03))
    return d


def test_fenetre_recherche_globale(qapp, db):
    from PySide6.QtCore import Qt
    from comptesbudget.ui.search import GlobalSearchDialog
    dlg = GlobalSearchDialog(None, db)

    def ids():
        return sorted(dlg.model.item(r, 0).data(Qt.UserRole)
                      for r in range(dlg.model.rowCount()))
    dlg.edit.setText("1,03")
    assert ids() == ["frais"]
    dlg.edit.setText("1,03 €")
    assert ids() == ["frais"]
    dlg.edit.setText("151")
    assert ids() == ["courses"]


def test_fenetre_onglet_operations(qapp, db):
    from comptesbudget.ui.views.operations import OperationsView
    v = OperationsView(db)
    v.period = "all"
    v.reload_from_db()
    v.search.setText("1,03")
    assert sorted(t["id"] for t in v.filtered) == ["frais"]
