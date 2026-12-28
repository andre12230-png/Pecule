"""Déplier une opération ventilée située en bas de la partie visible de la
liste doit montrer ses parts (essai à la main du 28-12-2026 : elles restaient
hors de vue, il fallait faire défiler)."""

from PySide6.QtCore import Qt

from comptesbudget.database import Database
from comptesbudget.ui.models import PART_ROLE


def _tx(**kw):
    base = {
        "id": "tx", "date": "2026-06-10", "date_valeur": "2026-06-10",
        "libelle": "SUPERMARCHE", "libelle_op": "SUPERMARCHE", "reference": "",
        "type": "", "categorie": "Alimentation", "sous_cat": "", "info": "",
        "montant": -100.0, "pointee": 0,
    }
    base.update(kw)
    return base


def _base(tmp_path, avant=40, apres=40):
    """Une opération ventilée en trois parts, entourée d'opérations ordinaires
    (`apres` sont plus récentes, donc affichées au-dessus d'elle)."""
    db = Database(str(tmp_path / "t.db"))
    for i in range(avant):
        db.insert_tx(_tx(id=f"av{i}", date="2026-05-01",
                         date_valeur="2026-05-01", montant=-1.0))
    for i in range(apres):
        db.insert_tx(_tx(id=f"ap{i}", date="2026-07-01",
                         date_valeur="2026-07-01", montant=-1.0))
    db.insert_tx(_tx(id="ventilee"))
    db.enregistrer_parts("ventilee", [
        {"categorie": "Alimentation", "sous_cat": "", "montant": -60.0},
        {"categorie": "Maison", "sous_cat": "", "montant": -30.0},
        {"categorie": "Loisirs", "sous_cat": "", "montant": -10.0}])
    return db


def _ligne(v):
    for r in range(v.model.rowCount()):
        item = v.model.item(r, 0)
        if item.data(Qt.UserRole) == "ventilee" and not item.data(PART_ROLE):
            return r
    raise AssertionError("opération ventilée absente")


def _visible(v, ligne) -> bool:
    """La ligne est entière dans la partie visible du tableau."""
    r = v.table.visualRect(v.model.index(ligne, 4))
    return (not r.isEmpty() and r.top() >= 0
            and r.bottom() <= v.table.viewport().height())


def _en_bas_de_l_ecran(qapp, v):
    """Fait défiler pour que l'opération soit la dernière ligne visible."""
    v.table.scrollTo(v.model.index(_ligne(v), 4),
                     v.table.ScrollHint.PositionAtBottom)
    qapp.processEvents()
    assert _visible(v, _ligne(v))


def _afficher(qapp, fenetre):
    fenetre.resize(1300, 700)
    fenetre.show()
    qapp.processEvents()


def _operations(qapp, db):
    from comptesbudget.ui.views.operations import OperationsView
    v = OperationsView(db)
    v.period = "all"
    v.reload_from_db()
    _afficher(qapp, v)
    return v


def _cliquer(qapp, v):
    v.handle_click(v.model.index(_ligne(v), 4))
    qapp.processEvents()


def test_les_parts_sont_visibles_en_bas_de_l_ecran(qapp, tmp_path):
    v = _operations(qapp, _base(tmp_path))
    _en_bas_de_l_ecran(qapp, v)
    _cliquer(qapp, v)
    mere = _ligne(v)
    assert all(_visible(v, mere + k) for k in range(4))


def test_les_parts_sont_visibles_a_la_toute_fin_de_la_liste(qapp, tmp_path):
    v = _operations(qapp, _base(tmp_path, avant=0))
    v.table.scrollToBottom()
    qapp.processEvents()
    _cliquer(qapp, v)
    mere = _ligne(v)
    assert all(_visible(v, mere + k) for k in range(4))


def test_la_liste_ne_bouge_pas_si_les_parts_tiennent_deja(qapp, tmp_path):
    v = _operations(qapp, _base(tmp_path))
    v.table.scrollTo(v.model.index(_ligne(v), 4),
                     v.table.ScrollHint.PositionAtCenter)
    qapp.processEvents()
    avant = v.table.verticalScrollBar().value()
    _cliquer(qapp, v)
    assert v.table.verticalScrollBar().value() == avant


def test_replier_ne_fait_pas_defiler(qapp, tmp_path):
    v = _operations(qapp, _base(tmp_path))
    _en_bas_de_l_ecran(qapp, v)
    _cliquer(qapp, v)
    avant = v.table.verticalScrollBar().value()
    _cliquer(qapp, v)
    assert v.table.verticalScrollBar().value() == avant


def test_recherche_les_parts_sont_visibles_en_bas(qapp, tmp_path):
    from comptesbudget.ui.search import GlobalSearchDialog
    v = GlobalSearchDialog(None, _base(tmp_path))
    _afficher(qapp, v)
    _en_bas_de_l_ecran(qapp, v)
    v._clic(v.model.index(_ligne(v), 4))
    qapp.processEvents()
    mere = _ligne(v)
    assert all(_visible(v, mere + k) for k in range(4))
