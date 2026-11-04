"""Recherche limitée à un champ, et impression de la Recherche globale
(demande d'un utilisateur, 04/11/2026).

Il cherchait une station-service dont le libellé contient « Total » ; une
autre opération avait pour note « Total de cb » et ressortait aussi, parce
que la recherche fouille à la fois le libellé et la note. Un menu
« Chercher dans : Tout / Libellé / Note » permet de viser un seul champ.
« Tout » reste le choix de départ : rien ne change pour qui ne s'en sert pas.

Il voulait aussi imprimer le résultat de la Recherche globale : un bouton
« 🖨 Imprimer… » ouvre le même aperçu que l'onglet Opérations.
"""
import pytest

from comptesbudget.database import Database


def _tx(**kw):
    base = {
        "id": "x", "date": "2026-06-01", "date_valeur": "2026-06-01",
        "libelle": "OP", "libelle_op": "OP", "reference": "", "type": "",
        "categorie": "Non classé", "sous_cat": "", "info": "",
        "montant": -10.0, "pointee": 0,
    }
    base.update(kw)
    return base


@pytest.fixture
def db(tmp_path):
    """Trois opérations inventées : la station, le débit différé dont la
    note contient le même mot, et une troisième sans rapport."""
    d = Database(str(tmp_path / "r.db"))
    d.insert_tx(_tx(id="station", libelle="STATION TOTAL", libelle_op="STATION TOTAL",
                    montant=-50.0))
    d.insert_tx(_tx(id="differe", libelle="DEBIT CB DIFFERE",
                    libelle_op="DEBIT CB DIFFERE", info="Total de cb",
                    montant=-400.0, date="2026-06-30", date_valeur="2026-06-30"))
    d.insert_tx(_tx(id="cafe", libelle="CAFE", libelle_op="CAFE", montant=-2.0))
    return d


# ── Le calcul, sans écran ───────────────────────────────────────────────────

def test_mots_cherches_ignore_accents_signe_et_euro():
    from comptesbudget.recherche import mots_cherches
    assert mots_cherches("  Différé  -45,30 € ") == ["differe", "45,30"]
    assert mots_cherches("") == []


def test_correspond_selon_le_champ():
    from comptesbudget.recherche import correspond
    differe = _tx(libelle="DEBIT CB DIFFERE", info="Total de cb")
    assert correspond(differe, ["total"], "tout")
    assert not correspond(differe, ["total"], "libelle")
    assert correspond(differe, ["total"], "note")
    assert correspond(differe, ["differe"], "libelle")
    assert not correspond(differe, ["differe"], "note")


def test_libelle_couvre_aussi_le_libelle_d_origine():
    """Le libellé d'origine de la banque compte comme libellé."""
    from comptesbudget.recherche import correspond
    t = _tx(libelle="Essence", libelle_op="STATION TOTAL")
    assert correspond(t, ["total"], "libelle")


def test_aucun_mot_garde_tout():
    from comptesbudget.recherche import correspond
    assert correspond(_tx(), [], "note")


# ── Onglet Opérations ───────────────────────────────────────────────────────

def _vue(db):
    from comptesbudget.ui.views.operations import OperationsView
    v = OperationsView(db)
    v.period = "all"
    v.reload_from_db()
    return v


def _ids(v):
    return sorted(t["id"] for t in v.filtered)


def test_operations_tout_par_defaut(qapp, db):
    v = _vue(db)
    assert v.champ_recherche.currentData() == "tout"
    v.search.setText("total")
    assert _ids(v) == ["differe", "station"]


def test_operations_libelle_seulement(qapp, db):
    v = _vue(db)
    v.search.setText("total")
    v.champ_recherche.setCurrentIndex(v.champ_recherche.findData("libelle"))
    assert _ids(v) == ["station"]


def test_operations_note_seulement(qapp, db):
    v = _vue(db)
    v.champ_recherche.setCurrentIndex(v.champ_recherche.findData("note"))
    v.search.setText("total")
    assert _ids(v) == ["differe"]


def test_operations_montant_et_date_seulement_avec_tout(qapp, db):
    """Un montant n'est ni un libellé ni une note."""
    v = _vue(db)
    v.search.setText("400")
    assert _ids(v) == ["differe"]
    v.champ_recherche.setCurrentIndex(v.champ_recherche.findData("libelle"))
    assert _ids(v) == []


def test_operations_feuille_imprimee_dit_le_champ(qapp, db):
    from comptesbudget.ui.impression import criteres_operations
    v = _vue(db)
    v.search.setText("total")
    assert "Recherche : « total »" in criteres_operations(v)
    v.champ_recherche.setCurrentIndex(v.champ_recherche.findData("libelle"))
    assert "Recherche : « total », dans le libellé" in criteres_operations(v)


# ── Recherche globale ───────────────────────────────────────────────────────

def _globale(db):
    from comptesbudget.ui.search import GlobalSearchDialog
    return GlobalSearchDialog(None, db)


def _ids_globale(dlg):
    from PySide6.QtCore import Qt
    return sorted(dlg.model.item(r, 0).data(Qt.UserRole)
                  for r in range(dlg.model.rowCount()))


def test_globale_tout_par_defaut(qapp, db):
    dlg = _globale(db)
    assert dlg.champ_recherche.currentData() == "tout"
    dlg.edit.setText("total")
    assert _ids_globale(dlg) == ["differe", "station"]


def test_globale_libelle_puis_note(qapp, db):
    dlg = _globale(db)
    dlg.edit.setText("total")
    dlg.champ_recherche.setCurrentIndex(dlg.champ_recherche.findData("libelle"))
    assert _ids_globale(dlg) == ["station"]
    dlg.champ_recherche.setCurrentIndex(dlg.champ_recherche.findData("note"))
    assert _ids_globale(dlg) == ["differe"]


def test_globale_tout_garde_la_categorie(qapp, db):
    """La Recherche globale cherchait déjà dans la catégorie : « Tout »
    continue de le faire."""
    dlg = _globale(db)
    dlg.edit.setText("non classe")
    assert len(_ids_globale(dlg)) == 3


def test_globale_imprimer(qapp, db):
    from comptesbudget.ui.search import ApercuRecherche
    dlg = _globale(db)
    dlg.edit.setText("total")
    dlg.champ_recherche.setCurrentIndex(dlg.champ_recherche.findData("libelle"))
    apercu = ApercuRecherche(dlg, db, dlg)
    texte = apercu.browser.toPlainText()
    assert "STATION TOTAL" in texte
    assert "DEBIT CB DIFFERE" not in texte and "CAFE" not in texte
    assert "Tout l'historique" in texte
    assert "Recherche : « total », dans le libellé" in texte
    assert "1 opération" in texte
    assert apercu.nom_pdf() == "recherche.pdf"


def test_globale_bouton_imprimer_present(qapp, db):
    dlg = _globale(db)
    assert dlg.b_imprimer.text() == "🖨 Imprimer…"
