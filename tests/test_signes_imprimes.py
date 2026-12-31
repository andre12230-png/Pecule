"""Signes des documents imprimés (31-12-2026).

Dans un PDF, l'icône du titre sortait énorme et couvrait le nom « Pécule »,
et la coche des opérations pointées disparaissait. Les trois documents
n'emploient donc que des lettres et des signes ordinaires.
"""
import re

import pytest

from comptesbudget.database import Database

# Émojis, coches et symboles que l'export en PDF rend mal.
SIGNES = re.compile("[\u2600-\u27bf\U0001f000-\U0001faff]")


@pytest.fixture
def fenetre(qapp, tmp_path):
    from comptesbudget.ui.main_window import MainWindow
    db = Database(str(tmp_path / "t.db"))
    db.set_solde_initial(1000.0, "2026-01-01")
    for i, (lib, pointee, prevue) in enumerate((
            ("ACHAT UN", 1, 0), ("ACHAT DEUX", 0, 0), ("ACHAT TROIS", 0, 1))):
        db.insert_tx({"id": f"o{i}", "date": "2026-02-10",
                      "date_valeur": "2026-02-10", "libelle": lib,
                      "libelle_op": "", "reference": "", "type": "",
                      "categorie": "Loisirs", "sous_cat": "", "info": "",
                      "montant": -10.0, "pointee": pointee, "prevue": prevue})
    w = MainWindow(db)
    for vue in (w.bilan_view, w.ops_view):
        vue.period = "2026-02"
        vue.refresh()
    return w


def _apercu(w, nom):
    from comptesbudget.ui.impression import ApercuBilan, ApercuOperations
    from comptesbudget.ui.report import MonthlyReportDialog
    if nom == "bilan":
        return ApercuBilan(w, w.db, w.bilan_view)
    if nom == "operations":
        return ApercuOperations(w, w.db, w.ops_view)
    return MonthlyReportDialog(w, w.db, "2026-02")


@pytest.mark.parametrize("nom", ["bilan", "operations", "rapport"])
def test_aucun_signe_que_le_pdf_rend_mal(fenetre, nom):
    texte = _apercu(fenetre, nom).browser.toPlainText()
    assert texte.startswith("Pécule — ")
    assert SIGNES.findall(texte) == []


def test_une_operation_pointee_se_lit_en_toutes_lettres(fenetre):
    lignes = _apercu(fenetre, "operations").browser.toPlainText().split("\n")
    # Une opération pointée, une prévue ; la troisième n'est ni l'une ni l'autre.
    assert lignes.count("pointée") == 1
    assert lignes.count("prévue") == 1


def test_la_notice_decrit_la_feuille_telle_qu_elle_sort():
    """Elle promettait encore une coche sur le papier."""
    from pathlib import Path
    from comptesbudget.ui.views import notice
    texte = Path(notice.__file__).read_text(encoding="utf-8")
    passage = texte.split("<h3>Imprimer</h3>")[1].split("</p>")[0]
    assert "✔" not in passage
    assert "« pointée »" in passage
