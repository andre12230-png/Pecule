"""Période au choix dans l'onglet Opérations (demande d'un utilisateur du
24-11-2026, option A choisie le 03-12-2026).

L'utilisateur voulait voir d'un coup les opérations « du 01-10 à aujourd'hui »,
pour retrouver un virement ou un chèque encaissé deux ou trois mois plus tard.
La barre du haut ne propose qu'un mois, une année ou tout l'historique.

Un bouton « 📅 Du … au … » de l'onglet Opérations choisit deux dates ; tant que
cette période est active, la barre du haut ne commande plus cet onglet (les
autres onglets la suivent toujours). Toutes les valeurs ici sont inventées.
"""
import csv
from datetime import date

import pytest

from comptesbudget.database import Database


def _op(i, d, montant, dv=None, pointee=1, libelle="ACHAT"):
    return {"id": f"op{i}", "date": d, "date_valeur": dv or d,
            "libelle": libelle, "libelle_op": libelle, "reference": "",
            "type": "Prelevement", "categorie": "Divers", "sous_cat": "",
            "info": "", "montant": montant, "pointee": pointee}


# Cinq opérations autour de la période du 01/10/2026 au 03/12/2026 : la veille
# et le lendemain restent dehors, les deux bornes sont dedans.
OPERATIONS = [
    _op(1, "2026-09-30", -10.0, libelle="VEILLE"),
    _op(2, "2026-10-01", -20.0, libelle="PREMIER JOUR"),
    _op(3, "2026-11-15", 100.0, libelle="CHEQUE ENCAISSE"),
    _op(4, "2026-12-03", -30.0, libelle="DERNIER JOUR"),
    _op(5, "2026-12-04", -40.0, libelle="LENDEMAIN"),
    # Achat carte du 28/09 débité le 05/10 : dedans en date de valeur
    # seulement.
    _op(6, "2026-09-28", -50.0, dv="2026-10-05", libelle="CARTE DIFFEREE"),
    # Non pointée d'un autre mois : « Non pointées » la montre toujours.
    _op(7, "2026-06-10", -60.0, pointee=0, libelle="OUBLIEE EN JUIN"),
]


@pytest.fixture
def fenetre(qapp, tmp_path):
    from comptesbudget.ui.main_window import MainWindow
    db = Database(str(tmp_path / "p.db"))
    db.set_solde_initial(1000.0, "2026-01-01")
    for op in OPERATIONS:
        db.insert_tx(op)
    w = MainWindow(db, ecrans_a_la_demande=True)
    w.ecrans.setCurrentWidget(w.ops_view)
    _barre(w, "2026-11")
    return w


def _barre(w, period):
    """Choisit une période dans la vraie barre du haut, comme un clic."""
    w.period_bar.choisir_periode(period)


def _mode(w, mode):
    """Choisit « operation » ou « valeur » dans la vraie barre du haut."""
    combo = w.period_bar.date_mode_combo
    combo.setCurrentIndex(combo.findData(mode))


def _libelles(vue):
    return {t["libelle"] for t in vue.operations_affichees()}


# ── Le filtre lui-même ───────────────────────────────────────────────────────

def test_bornes_comprises(fenetre):
    vue = fenetre.ops_view
    _mode(fenetre, "operation")
    assert vue.choisir_periode("2026-10-01", "2026-12-03")
    assert _libelles(vue) == {"PREMIER JOUR", "CHEQUE ENCAISSE", "DERNIER JOUR"}


def test_date_de_valeur(fenetre):
    """La date utilisée suit le réglage « date d'opération / date de valeur »
    de la barre du haut."""
    vue = fenetre.ops_view
    _mode(fenetre, "valeur")
    vue.choisir_periode("2026-10-01", "2026-12-03")
    assert "CARTE DIFFEREE" in _libelles(vue)
    _mode(fenetre, "operation")
    assert "CARTE DIFFEREE" not in _libelles(vue)


def test_les_autres_filtres_s_ajoutent(fenetre):
    vue = fenetre.ops_view
    _mode(fenetre, "operation")
    vue.choisir_periode("2026-10-01", "2026-12-03")
    vue.type_filter.setCurrentText("Crédit")
    assert _libelles(vue) == {"CHEQUE ENCAISSE"}


def test_non_pointees_garde_toutes_les_periodes(fenetre):
    vue = fenetre.ops_view
    vue.choisir_periode("2026-10-01", "2026-12-03")
    vue.pt_filter.setCurrentText("Non pointées")
    assert _libelles(vue) == {"OUBLIEE EN JUIN"}


# ── Barre du haut ────────────────────────────────────────────────────────────

def test_la_barre_du_haut_ne_commande_plus_cet_onglet(fenetre):
    vue = fenetre.ops_view
    _mode(fenetre, "operation")
    vue.choisir_periode("2026-10-01", "2026-12-03")
    _barre(fenetre, "2026-06")
    # Les autres onglets suivent la barre…
    assert fenetre.bilan_view.period == "2026-06"
    assert fenetre.budget_view.period == "2026-06"
    # … l'onglet Opérations garde sa période au choix.
    assert _libelles(vue) == {"PREMIER JOUR", "CHEQUE ENCAISSE", "DERNIER JOUR"}
    assert not vue.bandeau_periode.isHidden()


def test_revenir_a_la_barre_du_haut(fenetre):
    vue = fenetre.ops_view
    _mode(fenetre, "operation")
    vue.choisir_periode("2026-10-01", "2026-12-03")
    _barre(fenetre, "2026-06")
    vue.btn_revenir.click()
    assert vue.periode_choisie is None
    assert vue.bandeau_periode.isHidden()
    # La liste reprend le mois de la barre du haut.
    assert _libelles(vue) == {"OUBLIEE EN JUIN"}


def test_bandeau_et_compteur_citent_la_periode(fenetre):
    vue = fenetre.ops_view
    _mode(fenetre, "operation")
    vue.choisir_periode("2026-10-01", "2026-12-03")
    texte = vue.lbl_periode.text().replace("<b>", "").replace("</b>", "")
    assert "Période au choix : du 01/10/2026 au 03/12/2026" in texte
    assert "Revenir à la barre du haut" in vue.btn_revenir.text()
    assert vue.lbl_count.text() == "3 opérations du 01/10/2026 au 03/12/2026"


def test_rien_n_est_memorise(fenetre, qapp):
    """Un nouveau lancement rouvre sur la barre du haut : rien en base."""
    from comptesbudget.ui.views.operations import OperationsView
    fenetre.ops_view.choisir_periode("2026-10-01", "2026-12-03")
    autre = OperationsView(fenetre.db)
    assert autre.periode_choisie is None


# ── Export, impression, solde ────────────────────────────────────────────────

def test_export_csv_limite_a_la_periode(fenetre, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QFileDialog, QMessageBox
    vue = fenetre.ops_view
    _mode(fenetre, "operation")
    vue.choisir_periode("2026-10-01", "2026-12-03")
    chemin = tmp_path / "sortie.csv"
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        lambda *a, **k: (str(chemin), ""))
    monkeypatch.setattr(QMessageBox, "exec", lambda self: QMessageBox.Close)
    vue.exporter_csv()
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        lignes = list(csv.reader(f, delimiter=";"))
    assert sorted(l[0] for l in lignes[1:]) == [
        "01/10/2026", "03/12/2026", "15/11/2026"]


def test_impression_limitee_a_la_periode(fenetre):
    from comptesbudget.ui.impression import ApercuOperations
    vue = fenetre.ops_view
    _mode(fenetre, "operation")
    vue.choisir_periode("2026-10-01", "2026-12-03")
    texte = ApercuOperations(fenetre, fenetre.db, vue).browser.toPlainText()
    assert "Du 01/10/2026 au 03/12/2026" in texte
    assert "CHEQUE ENCAISSE" in texte and "DERNIER JOUR" in texte
    assert "VEILLE" not in texte and "LENDEMAIN" not in texte
    assert "3 opérations" in texte


def test_solde_en_face_de_chaque_operation_inchange(fenetre):
    """Le solde après chaque opération se calcule sur tout le compte : une
    période au choix ne le change pas."""
    vue = fenetre.ops_view
    _mode(fenetre, "operation")
    _barre(fenetre, "all")
    avant = {t["id"]: t["solde_courant"] for t in vue.filtered}
    vue.choisir_periode("2026-10-01", "2026-12-03")
    apres = {t["id"]: t["solde_courant"] for t in vue.filtered}
    assert apres and all(apres[i] == avant[i] for i in apres)


# ── Dates inversées ──────────────────────────────────────────────────────────

def test_dates_inversees_refusees_par_la_vue(fenetre):
    vue = fenetre.ops_view
    assert not vue.choisir_periode("2026-12-03", "2026-10-01")
    assert vue.periode_choisie is None


def test_dates_inversees_refusees_par_la_fenetre(qapp):
    from PySide6.QtCore import QDate
    from PySide6.QtWidgets import QDialog
    from comptesbudget.ui.periode_au_choix import (
        PeriodeAuChoixDialog, erreur_periode)
    assert erreur_periode(date(2026, 12, 3), date(2026, 10, 1))
    assert erreur_periode(date(2026, 10, 1), date(2026, 10, 1)) == ""
    dlg = PeriodeAuChoixDialog(None, "2026-11", aujourd_hui=date(2026, 12, 3))
    dlg.debut.setDate(QDate(2026, 12, 3))
    dlg.fin.setDate(QDate(2026, 10, 1))
    dlg.accept()
    assert dlg.result() != QDialog.Accepted
    assert "avant" in dlg.lbl_erreur.text()
    assert not dlg.lbl_erreur.isHidden()


# ── Raccourcis de la fenêtre ─────────────────────────────────────────────────

def test_raccourcis():
    from comptesbudget.ui.periode_au_choix import raccourcis
    jour = date(2026, 12, 3)
    r = raccourcis(jour, "2026-10")
    # 30 derniers jours, aujourd'hui compris (demandé le 03-12-2026).
    assert r["30 derniers jours"] == (date(2026, 11, 4), jour)
    assert list(r)[0] == "30 derniers jours"
    assert r["3 derniers mois"] == (date(2026, 9, 3), jour)
    assert r["Depuis le début de l'année"] == (date(2026, 1, 1), jour)
    assert r["Depuis le 1er du mois affiché"] == (date(2026, 10, 1), jour)
    # Fin de mois plus courte : le 31/05 recule au 28/02 (pas d'erreur).
    assert raccourcis(date(2026, 5, 31), "all")["3 derniers mois"][0] == \
        date(2026, 2, 28)
    # Sans mois affiché (une année, tout l'historique) : pas ce raccourci.
    assert "Depuis le 1er du mois affiché" not in raccourcis(jour, "2026")


def test_trimestre_precedent():
    """Le trimestre civil entier avant celui d'aujourd'hui (demandé le
    03-12-2026)."""
    from comptesbudget.ui.periode_au_choix import raccourcis
    cle = "Trimestre précédent"
    # Décembre : le trimestre précédent va de juillet à septembre.
    assert raccourcis(date(2026, 12, 3), "all")[cle] == \
        (date(2026, 7, 1), date(2026, 9, 30))
    assert raccourcis(date(2026, 12, 31), "2026")[cle] == \
        (date(2026, 7, 1), date(2026, 9, 30))
    # Janvier : on recule d'une année, d'octobre à décembre.
    assert raccourcis(date(2027, 1, 15), "all")[cle] == \
        (date(2026, 10, 1), date(2026, 12, 31))
    # Premier jour d'un trimestre : le précédent, pas le trimestre en cours.
    assert raccourcis(date(2026, 4, 1), "all")[cle] == \
        (date(2026, 1, 1), date(2026, 3, 31))
    # Fin de juin : 30 jours, pas 31.
    assert raccourcis(date(2026, 8, 20), "all")[cle] == \
        (date(2026, 4, 1), date(2026, 6, 30))


def test_la_fenetre_tient_dans_1280_pixels(qapp):
    """Charte : jamais plus large que 1280 px. Avec cinq raccourcis sur une
    seule rangée, elle en demandait près de 1400 (03-12-2026)."""
    from comptesbudget.ui.periode_au_choix import PeriodeAuChoixDialog
    dlg = PeriodeAuChoixDialog(None, "2026-11", aujourd_hui=date(2026, 12, 3))
    assert dlg.sizeHint().width() <= 1280


def test_la_fenetre_part_de_la_periode_choisie(qapp):
    from PySide6.QtCore import QDate
    from comptesbudget.ui.periode_au_choix import PeriodeAuChoixDialog
    dlg = PeriodeAuChoixDialog(None, "2026-11", aujourd_hui=date(2026, 12, 3),
                               actuelle=("2026-10-01", "2026-12-03"))
    assert dlg.debut.date() == QDate(2026, 10, 1)
    assert dlg.fin.date() == QDate(2026, 12, 3)
    assert dlg.debut.displayFormat() == "dd/MM/yyyy"
    assert dlg.valeurs() == ("2026-10-01", "2026-12-03")
