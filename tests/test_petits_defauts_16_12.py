"""Petits défauts du contrôle à la main du 16-12-2026. Données inventées.

1. Écran Catégories : la sous-catégorie était coupée (« Boulangeries-… »)
   même dans une grande fenêtre : le plafond de largeur des colonnes de
   texte s'appliquait alors qu'il restait de la place.
2. Aperçu du rapport du mois et Recherche globale : fenêtres trop étroites
   à l'ouverture (760 et 1 000 px).
3. Bilan, paiements en plusieurs fois : une suite de dates
   (« 05/01, 05/02, 05/03, 05/04 ») difficile à lire.
4. « Générer les échéances du mois » : « Créer les opérations » restait
   actif avec 0 opération à créer.
5. Messages « PDF enregistré », « Données exportées » et export CSV : le
   chemin s'écrivait avec des « / ».
6. « Importer un relevé » et « Fusionner un export » s'ouvraient dans le
   dossier de lancement du programme au lieu du dernier dossier choisi.
"""
import os

import pytest

from comptesbudget.database import Database


@pytest.fixture
def base(tmp_path):
    db = Database(str(tmp_path / "comptes.db"))
    db.set_setting("initial_date", "2026-01-01")
    db.set_setting("initial_balance", "100.0")
    return db


def _tx(id_, jour, montant, libelle, cat="Alimentation", sous_cat=""):
    return {"id": id_, "date": jour, "date_valeur": jour, "libelle": libelle,
            "libelle_op": libelle, "reference": "", "type": "Carte bancaire",
            "categorie": cat, "sous_cat": sous_cat, "info": "",
            "montant": montant, "pointee": 0}


# ─────────────── 1. Sous-catégorie entière quand la place ne manque pas ─────

def _tableau(qapp, largeur, sous_cat):
    from PySide6.QtWidgets import QTableView
    from comptesbudget.ui.models import (TxTableModel, ajuster_colonnes_texte,
                                         colonnes_des_operations)
    modele = TxTableModel()
    table = QTableView()
    table.setModel(modele)
    colonnes_des_operations(table)
    modele.load([_tx("a", "2026-03-05", -6.5, "BOULANGERIE DU CENTRE",
                          sous_cat=sous_cat)])
    table.resize(largeur, 300)
    table.show()
    qapp.processEvents()
    ajuster_colonnes_texte(table)
    return table


def test_sous_categorie_longue_entiere_dans_une_grande_fenetre(qapp):
    # 34 caractères : au-delà du plafond de 24 caractères de la colonne.
    sc = "Boulangeries-pâtisseries artisanes"
    table = _tableau(qapp, 3000, sc)
    entete = table.horizontalHeader()
    assert entete.sectionSize(5) >= table.sizeHintForColumn(5), (
        f"Sous-catégorie {entete.sectionSize(5)} px pour "
        f"{table.sizeHintForColumn(5)} px de texte")
    assert entete.length() <= table.viewport().width() + 1


def test_a_l_etroit_le_plafond_tient_toujours(qapp):
    """Sans place de reste, la colonne garde son plafond : le tableau ne
    déborde pas (raison du plafond, 06-11-2026)."""
    from comptesbudget.ui.models import PLAFONDS_PAR_COLONNE
    sc = "Boulangeries-pâtisseries artisanes"
    table = _tableau(qapp, 700, sc)
    caractere = table.fontMetrics().averageCharWidth()
    assert table.horizontalHeader().sectionSize(5) <= (
        caractere * PLAFONDS_PAR_COLONNE[5])


# ─────────────── 2. Fenêtres assez larges à l'ouverture ─────────────────────

def _attendu(qapp, largeur, hauteur):
    ecran = qapp.primaryScreen().availableGeometry()
    return (min(largeur, int(ecran.width() * 0.9)),
            min(hauteur, int(ecran.height() * 0.9)))


def test_recherche_globale_s_ouvre_plus_large(qapp, base):
    from comptesbudget.ui.search import GlobalSearchDialog
    from comptesbudget.ui.widgets import LARGEUR_RECHERCHE, HAUTEUR_RECHERCHE
    dlg = GlobalSearchDialog(None, base)
    assert LARGEUR_RECHERCHE >= 1250
    assert (dlg.width(), dlg.height()) == _attendu(
        qapp, LARGEUR_RECHERCHE, HAUTEUR_RECHERCHE)


def test_apercu_du_rapport_s_ouvre_plus_grand(qapp, base):
    from comptesbudget.ui.report import MonthlyReportDialog
    from comptesbudget.ui.widgets import LARGEUR_APERCU, HAUTEUR_APERCU
    dlg = MonthlyReportDialog(None, base, "2026-03")
    assert LARGEUR_APERCU >= 900 and HAUTEUR_APERCU >= 800
    assert (dlg.width(), dlg.height()) == _attendu(
        qapp, LARGEUR_APERCU, HAUTEUR_APERCU)


def test_une_fenetre_ne_depasse_jamais_l_ecran(qapp):
    from PySide6.QtWidgets import QDialog
    from comptesbudget.ui.widgets import taille_dans_l_ecran
    dlg = QDialog()
    taille_dans_l_ecran(dlg, 10_000, 10_000)
    ecran = qapp.primaryScreen().availableGeometry()
    assert dlg.width() <= ecran.width() and dlg.height() <= ecran.height()


# ─────────────── 3. Paiements en plusieurs fois lisibles ───────────────────

def test_plusieurs_fois_dit_du_au_et_non_une_suite_de_dates():
    from comptesbudget.ui.views.bilan import BilanView
    ops = [_tx(str(i), f"2026-0{i}-05", -25.0, "BOUTIQUE EN LIGNE")
           for i in (1, 2, 3, 4)]
    texte = BilanView._texte_plusieurs_fois(ops)
    assert "BOUTIQUE EN LIGNE — 4 × 25,00 €, du 05/01 au 05/04" in texte, texte
    assert "05/02" not in texte


def test_plusieurs_fois_une_ou_deux_echeances():
    from comptesbudget.ui.views.bilan import BilanView
    une = BilanView._texte_plusieurs_fois(
        [_tx("a", "2026-02-05", -25.0, "BOUTIQUE")])
    assert "BOUTIQUE — 1 × 25,00 €, le 05/02" in une, une
    deux = BilanView._texte_plusieurs_fois(
        [_tx("a", "2026-02-05", -25.0, "BOUTIQUE"),
         _tx("b", "2026-03-05", -25.0, "BOUTIQUE")])
    assert "le 05/02 et le 05/03" in deux, deux


# ─────────────── 4. Rien à créer : le bouton est grisé ──────────────────────

def _echeance(deja, coche):
    return {"date": "2026-03-10", "libelle": "ABONNEMENT", "montant": -10.0,
            "categorie": "Loisirs", "_deja": deja, "_default": coche,
            "_passee": False}


def test_creer_les_operations_grise_s_il_n_y_a_rien_a_creer(qapp):
    from comptesbudget.ui.assistants import GenererEcheancesDialog
    dlg = GenererEcheancesDialog(
        None, lambda mois: [_echeance(True, False)], "2026-03", ["2026-03"])
    assert not dlg.btn_apply.isEnabled()


def test_creer_les_operations_suit_les_cases(qapp):
    from comptesbudget.ui.assistants import GenererEcheancesDialog
    dlg = GenererEcheancesDialog(
        None, lambda mois: [_echeance(False, True)], "2026-03", ["2026-03"])
    assert dlg.btn_apply.isEnabled()
    dlg._set_all(False)
    assert not dlg.btn_apply.isEnabled()
    dlg._set_all(True)
    assert dlg.btn_apply.isEnabled()


# ─────────────── 5. Chemins écrits à la façon de Windows ───────────────────

@pytest.fixture
def messages(monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    vus = []
    monkeypatch.setattr(QMessageBox, "information",
                        lambda parent, titre, texte, *a, **k: vus.append(texte))
    return vus


def _avec_barres(chemin) -> str:
    """Le chemin tel que le rend la fenêtre de Qt : avec des « / »."""
    return str(chemin).replace("\\", "/")


def test_pdf_enregistre_ecrit_le_chemin_avec_des_antislashs(
        qapp, base, tmp_path, monkeypatch, messages):
    from PySide6.QtWidgets import QFileDialog
    from comptesbudget.ui.report import MonthlyReportDialog
    cible = tmp_path / "rapport.pdf"
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        lambda *a, **k: (_avec_barres(cible), ""))
    MonthlyReportDialog(None, base, "2026-03")._save_pdf()
    assert messages and os.path.normpath(str(cible)) in messages[-1], messages
    if os.sep == "\\":
        assert "/" not in messages[-1]


def test_donnees_exportees_ecrit_le_chemin_avec_des_antislashs(
        qapp, base, tmp_path, monkeypatch, messages):
    from PySide6.QtWidgets import QFileDialog
    from comptesbudget.ui.main_window import MainWindow
    cible = tmp_path / "export.json"
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        lambda *a, **k: (_avec_barres(cible), ""))
    MainWindow(base).action_export()
    assert messages and os.path.normpath(str(cible)) in messages[-1], messages


def test_export_csv_ecrit_le_chemin_avec_des_antislashs(
        qapp, base, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QFileDialog, QMessageBox
    from comptesbudget.ui.views.operations import OperationsView
    base.insert_tx(_tx("a", "2026-03-05", -6.5, "BOULANGERIE"))
    vue = OperationsView(base)
    vue.period = "all"
    vue.reload_from_db()
    cible = tmp_path / "operations.csv"
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        lambda *a, **k: (_avec_barres(cible), ""))
    textes = []
    monkeypatch.setattr(QMessageBox, "exec",
                        lambda boite: textes.append(boite.text()) or 0)
    vue.exporter_csv()
    assert textes and os.path.normpath(str(cible)) in textes[-1], textes


# ─────────────── 6. Le dernier dossier est retenu ──────────────────────────

@pytest.fixture
def dossiers_proposes(monkeypatch):
    """Remplace « Ouvrir » : retient le dossier proposé (3e argument) et
    répond par le fichier mis dans `reponse`."""
    from PySide6.QtWidgets import QFileDialog
    etat = {"vus": [], "reponse": ""}

    def fausse_fenetre(*args, **kwargs):
        etat["vus"].append(args[2] if len(args) > 2 else kwargs.get("dir", ""))
        return etat["reponse"], ""
    monkeypatch.setattr(QFileDialog, "getOpenFileName", fausse_fenetre)
    return etat


def test_importer_un_releve_rouvre_le_dernier_dossier(
        qapp, base, tmp_path, monkeypatch, dossiers_proposes):
    from comptesbudget.ui.main_window import MainWindow
    fenetre = MainWindow(base)
    monkeypatch.setattr(fenetre, "_import_files", lambda chemins: None)
    releves = tmp_path / "releves"
    releves.mkdir()
    # Premier passage : jamais le dossier de lancement (chaîne vide).
    dossiers_proposes["reponse"] = _avec_barres(releves / "mars.csv")
    fenetre.action_import()
    assert dossiers_proposes["vus"][0] != ""
    # Deuxième passage, même après un redémarrage : le dossier du relevé.
    fenetre2 = MainWindow(base)
    monkeypatch.setattr(fenetre2, "_import_files", lambda chemins: None)
    dossiers_proposes["reponse"] = ""
    fenetre2.action_import()
    assert (os.path.normcase(os.path.normpath(dossiers_proposes["vus"][1]))
            == os.path.normcase(str(releves)))


def test_fusionner_un_export_rouvre_le_dernier_dossier(
        qapp, base, tmp_path, monkeypatch, dossiers_proposes):
    from PySide6.QtWidgets import QMessageBox
    from comptesbudget.ui.main_window import MainWindow
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    fenetre = MainWindow(base)
    exports = tmp_path / "exports"
    exports.mkdir()
    fichier = exports / "comptes_export.json"
    fichier.write_text("{}", encoding="utf-8")
    dossiers_proposes["reponse"] = _avec_barres(fichier)
    fenetre.action_import_json()
    assert dossiers_proposes["vus"][0] != ""
    dossiers_proposes["reponse"] = ""
    fenetre.action_import_json()
    assert (os.path.normcase(os.path.normpath(dossiers_proposes["vus"][1]))
            == os.path.normcase(str(exports)))


def test_un_dossier_disparu_n_est_plus_propose(qapp, tmp_path):
    from comptesbudget.ui.widgets import dossier_retenu, retenir_dossier
    disparu = tmp_path / "parti"
    disparu.mkdir()
    retenir_dossier("essai", str(disparu / "x.csv"))
    assert os.path.normcase(dossier_retenu("essai", "SECOURS")) == \
        os.path.normcase(str(disparu))
    disparu.rmdir()
    assert dossier_retenu("essai", "SECOURS") == "SECOURS"
