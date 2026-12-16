"""Le tri de la liste des Opérations est retenu d'un lancement à l'autre.

Avant, la liste revenait toujours à « date de valeur, la plus récente en
haut » : qui préfère les plus récentes en bas devait recliquer à chaque
ouverture de Pécule."""

from PySide6.QtCore import Qt

from comptesbudget import theme
from comptesbudget.database import Database
from comptesbudget.ui.models import TxTableModel


def _base(tmp_path):
    db = Database(str(tmp_path / "tri.db"))
    db.set_setting("initial_balance", "0")
    for i, (libelle, montant) in enumerate(
            [("BOULANGERIE", -10.0), ("ASSURANCE", -30.0), ("CINEMA", -20.0)]):
        jour = f"2026-06-0{i + 1}"
        db.insert_tx({"id": f"a{i}", "date": jour, "date_valeur": jour,
                      "libelle": libelle, "libelle_op": libelle,
                      "reference": "", "type": "Carte bancaire",
                      "categorie": "Loisirs", "sous_cat": "", "info": "",
                      "montant": montant, "pointee": 1})
    return db


def _ouvrir(db):
    """La vue telle qu'elle s'ouvre au lancement de Pécule."""
    from comptesbudget.ui.views.operations import OperationsView
    vue = OperationsView(db)
    vue.period = "all"
    vue.reload_from_db()
    return vue


def _tri(vue):
    entete = vue.table.horizontalHeader()
    return entete.sortIndicatorSection(), entete.sortIndicatorOrder()


def _libelles(vue):
    colonne = TxTableModel.HEADERS.index("Libellé")
    return [vue.model.index(i, colonne).data()
            for i in range(vue.model.rowCount())]


def test_sans_choix_la_plus_recente_en_haut(qapp, tmp_path):
    vue = _ouvrir(_base(tmp_path))
    assert _tri(vue) == (TxTableModel.COL_DATE_VALEUR, Qt.DescendingOrder)
    assert _libelles(vue) == ["CINEMA", "ASSURANCE", "BOULANGERIE"]


def test_les_plus_recentes_en_bas_sont_retenues(qapp, tmp_path):
    db = _base(tmp_path)
    vue = _ouvrir(db)
    vue.table.sortByColumn(TxTableModel.COL_DATE_VALEUR, Qt.AscendingOrder)

    relance = _ouvrir(db)
    assert _tri(relance) == (TxTableModel.COL_DATE_VALEUR, Qt.AscendingOrder)
    assert _libelles(relance) == ["BOULANGERIE", "ASSURANCE", "CINEMA"]


def test_un_vrai_clic_sur_l_en_tete_est_retenu(qapp, tmp_path):
    """Le geste de l'utilisateur : un clic sur « Date valeur » retourne le
    tri, et Pécule le reprend à l'ouverture suivante."""
    from PySide6.QtCore import QPoint
    from PySide6.QtTest import QTest

    db = _base(tmp_path)
    vue = _ouvrir(db)
    vue.resize(1280, 720)
    vue.show()
    qapp.processEvents()
    entete = vue.table.horizontalHeader()
    colonne = TxTableModel.COL_DATE_VALEUR
    x = entete.sectionViewportPosition(colonne) + entete.sectionSize(colonne) // 2
    QTest.mouseClick(entete.viewport(), Qt.LeftButton,
                     pos=QPoint(x, entete.height() // 2))
    assert _tri(vue) == (colonne, Qt.AscendingOrder)
    vue.close()

    assert _tri(_ouvrir(db)) == (colonne, Qt.AscendingOrder)


def test_une_autre_colonne_est_retenue_aussi(qapp, tmp_path):
    db = _base(tmp_path)
    colonne = TxTableModel.COL_DATE_VALEUR + 1
    vue = _ouvrir(db)
    vue.table.sortByColumn(colonne, Qt.AscendingOrder)
    attendu = _libelles(vue)

    relance = _ouvrir(db)
    assert _tri(relance) == (colonne, Qt.AscendingOrder)
    assert _libelles(relance) == attendu


def test_reglage_abime_revient_au_tri_habituel(qapp, tmp_path):
    db = _base(tmp_path)
    for colonne, sens in [("abc", "croissant"), ("99", "croissant"),
                          ("-1", "n'importe quoi")]:
        reglages = theme.preferences()
        reglages.setValue("operations/tri_colonne", colonne)
        reglages.setValue("operations/tri_sens", sens)
        reglages.sync()
        vue = _ouvrir(db)
        assert _tri(vue) == (TxTableModel.COL_DATE_VALEUR, Qt.DescendingOrder)


def test_le_tri_ne_touche_pas_a_la_base(qapp, tmp_path):
    """Un réglage d'affichage : il ne doit ni grossir comptes.db, ni faire
    passer les réglages pour « plus récents » lors d'une fusion d'exports."""
    db = _base(tmp_path)
    avant = db.get_setting("_meta_settings_updated_at", "")
    vue = _ouvrir(db)
    vue.table.sortByColumn(TxTableModel.COL_DATE_VALEUR, Qt.AscendingOrder)
    assert db.get_setting("_meta_settings_updated_at", "") == avant
