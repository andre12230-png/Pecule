"""Défauts de l'audit du 27-12-2026 (E1 à E5). Chaque test a d'abord échoué."""
import csv
import io
import os
import sqlite3
import subprocess
import sys
from datetime import date

import pytest
from PySide6.QtWidgets import QMessageBox

import comptesbudget.app as module_app
import comptesbudget.utils as utils
from comptesbudget import csv_import
from comptesbudget.csv_import import import_csv_text
from comptesbudget.database import Database
from comptesbudget.labels import charger_alias, clean_libelle
from comptesbudget.sync import write_sync_file
from comptesbudget.ui import main_window as module_fenetre
from comptesbudget.ui.main_window import MainWindow

AUJOURDHUI = date.today().isoformat()


def _tx(id_, jour, montant, pointee=1, **autres):
    return {"id": id_, "date": jour, "date_valeur": jour, "libelle": id_.upper(),
            "libelle_op": id_.upper(), "reference": "", "type": "",
            "categorie": "Alimentation", "sous_cat": "", "info": "",
            "montant": montant, "pointee": pointee, **autres}


# ── E1 : opération saisie avant la coupure d'un archivage ──────────────────
@pytest.fixture
def archivee(tmp_path):
    """1 000 € au départ, 100 € dépensés en 2022, le tout archivé : 900 €."""
    db = Database(str(tmp_path / "comptes.db"))
    db.set_setting("initial_balance", "1000")
    db.set_setting("initial_date", "2020-01-01")
    db.insert_tx(_tx("ancienne", "2022-03-01", -100.0))
    db.archiver("2022-12-31")
    yield db
    db.conn.close()


def _soldes(db):
    s = db.soldes_compte(db.compte_id, AUJOURDHUI)
    return s["banque"], s["attente"], s["comptable"]


@pytest.mark.parametrize("voir", [False, True])
def test_une_operation_tardive_compte_dans_le_solde(archivee, voir):
    assert _soldes(archivee) == (900.0, 0.0, 900.0)
    archivee.insert_tx(_tx("tardive", "2022-06-01", -50.0))
    archivee.set_voir_archives(voir)
    assert _soldes(archivee) == (850.0, 0.0, 850.0)


@pytest.mark.parametrize("voir", [False, True])
def test_une_operation_tardive_non_pointee_reste_en_attente(archivee, voir):
    archivee.insert_tx(_tx("tardive", "2022-06-01", -50.0, pointee=0))
    archivee.set_voir_archives(voir)
    assert _soldes(archivee) == (900.0, -50.0, 850.0)


def test_archiver_l_operation_tardive_ne_change_rien(archivee):
    archivee.insert_tx(_tx("tardive", "2022-06-01", -50.0))
    assert archivee.archiver("2022-12-31") == 1
    assert _soldes(archivee)[0] == 850.0
    archivee.desarchiver()
    assert _soldes(archivee)[0] == 850.0


def test_avant_le_vrai_depart_une_operation_ne_compte_toujours_pas(archivee):
    archivee.insert_tx(_tx("avant", "2019-06-01", -50.0))
    archivee.insert_tx(_tx("exclue", "2022-06-01", -70.0,
                           categorie="Transaction exclue"))
    assert _soldes(archivee) == (900.0, 0.0, 900.0)


@pytest.mark.parametrize("pointee", [0, 1])
def test_le_bilan_ne_dit_plus_que_l_operation_ne_compte_pas(qapp, archivee,
                                                           pointee):
    archivee.insert_tx(_tx("tardive", "2022-06-01", -50.0, pointee=pointee))
    w = MainWindow(archivee)
    assert w.bilan_view.hors_solde_alert.isHidden()
    # Une opération d'avant le vrai départ, elle, reste signalée, avec la
    # vraie date de départ et non le lendemain de la coupure.
    archivee.insert_tx(_tx("avant", "2019-06-01", -50.0))
    w.refresh_all()
    assert not w.bilan_view.hors_solde_alert.isHidden()
    texte = w.bilan_view.hors_solde_alert.text()
    assert "1 opération" in texte.replace("\xa0", " ")
    assert "01/01/2020" in texte


def test_le_solde_final_de_la_liste_compte_les_tardives(qapp, archivee):
    archivee.insert_tx(_tx("recente", "2024-02-01", -10.0))
    archivee.insert_tx(_tx("t1", "2022-06-01", -50.0))
    archivee.insert_tx(_tx("t2", "2022-07-01", -5.0, pointee=0))
    w = MainWindow(archivee, ecrans_a_la_demande=True)
    w.ecrans.setCurrentWidget(w.ops_view)
    soldes = {t["id"]: t["solde_courant"] for t in w.ops_view.transactions}
    assert soldes["recente"] == 835.0


# ── E2 : base interrompue ou occupée, prise pour une base abîmée ───────────
def _base_interrompue(chemin):
    """Une grosse écriture coupée net (courant, arrêt forcé) : SQLite laisse
    un fichier « -journal » qui permet de revenir en arrière."""
    code = (
        "import os, sqlite3, sys\n"
        "c = sqlite3.connect(sys.argv[1])\n"
        "c.execute('CREATE TABLE t (x)')\n"
        "c.executemany('INSERT INTO t VALUES (?)', [('a' * 500,)] * 500)\n"
        "c.commit()\n"
        "c.execute('PRAGMA cache_size = 5')\n"
        "c.execute(\"UPDATE t SET x = 'b' || x\")\n"
        "os._exit(1)\n")
    subprocess.run([sys.executable, "-c", code, str(chemin)], check=False)
    assert os.path.getsize(f"{chemin}-journal") > 0


def _contenu(chemin):
    c = sqlite3.connect(str(chemin))
    try:
        return c.execute("SELECT COUNT(*), MAX(x) FROM t").fetchone()
    finally:
        c.close()


def test_une_ecriture_interrompue_n_est_pas_une_base_abimee(tmp_path):
    base = tmp_path / "comptes.db"
    _base_interrompue(base)
    assert utils.base_saine(str(base))
    assert _contenu(base) == (500, "a" * 500)      # retour à l'état d'avant


def test_la_sauvegarde_du_jour_copie_l_etat_d_avant(tmp_path):
    base = tmp_path / "comptes.db"
    _base_interrompue(base)
    copie = utils.backup_db(str(base), dossier=str(tmp_path))
    assert _contenu(copie) == (500, "a" * 500)


@pytest.fixture
def attente_courte(monkeypatch):
    """SQLite patiente cinq secondes devant une base occupée : ici, non."""
    vrai = sqlite3.connect
    monkeypatch.setattr(sqlite3, "connect",
                        lambda *a, **k: vrai(*a, **{**k, "timeout": 0}))
    return vrai


def test_une_base_occupee_n_est_pas_une_base_abimee(tmp_path, attente_courte):
    base = tmp_path / "comptes.db"
    autre = attente_courte(str(base), isolation_level=None)
    autre.execute("CREATE TABLE t (x)")
    autre.execute("BEGIN EXCLUSIVE")
    try:
        with pytest.raises(utils.BaseInaccessible):
            utils.backup_db(str(base), dossier=str(tmp_path))
    finally:
        autre.close()


def test_l_ouverture_distingue_occupee_et_abimee(monkeypatch):
    vus = []

    def occupee():
        raise sqlite3.OperationalError("database is locked")
    monkeypatch.setattr(module_app, "Database", occupee)
    monkeypatch.setattr(module_app, "_prevenir_base_abimee",
                        lambda: vus.append("abîmée"))
    monkeypatch.setattr(module_app, "_prevenir_base_inaccessible",
                        lambda raison: vus.append(raison))
    assert module_app._ouvrir_base() is None
    assert len(vus) == 1 and vus[0] != "abîmée"
    assert "locked" not in vus[0]


def test_le_message_d_une_base_occupee_dit_de_ne_rien_remplacer():
    texte = module_app.message_base_inaccessible("La base est occupée.")
    assert "La base est occupée." in texte
    assert "Ne remplacez aucun fichier" in texte
    assert "abîmé" not in texte


def test_le_conseil_de_remplacement_parle_du_journal_reste_la(tmp_path):
    """Un « comptes.db-journal » oublié à côté d'une sauvegarde remise en
    place l'abîmerait à son tour."""
    assert "journal" not in module_app.message_base_abimee(str(tmp_path))
    (tmp_path / "comptes.db-journal").write_bytes(b"x")
    assert ("comptes.db-journal"
            in module_app.message_base_abimee(str(tmp_path)))


# ── E3 : les écrans cachés attendent d'être ouverts ────────────────────────
@pytest.fixture
def base(tmp_path):
    db = Database(str(tmp_path / "comptes.db"))
    db.insert_tx(_tx("courses", AUJOURDHUI, -50.0))
    yield db
    db.conn.close()


VUES = {"bilan_view": "refresh", "ops_view": "reload_from_db",
        "budget_view": "refresh", "cats_view": "refresh",
        "subs_view": "refresh", "rules_view": "refresh",
        "prev_view": "refresh"}


def _compter(w, monkeypatch):
    vus = []
    for nom, methode in VUES.items():
        vue = getattr(w, nom)
        vrai = getattr(vue, methode)
        monkeypatch.setattr(
            vue, methode,
            lambda *a, _n=nom, _v=vrai, **k: (vus.append(_n), _v(*a, **k))[1])
    return vus


@pytest.mark.parametrize("ecran", ["bilan_view", "budget_view", "prev_view"])
def test_un_changement_ne_recalcule_que_l_ecran_ouvert(qapp, base,
                                                      monkeypatch, ecran):
    w = MainWindow(base, ecrans_a_la_demande=True)
    w.ecrans.setCurrentWidget(getattr(w, ecran))
    vus = _compter(w, monkeypatch)
    w.refresh_all()
    assert vus == [ecran]


def test_un_ecran_ouvert_apres_un_changement_est_a_jour(qapp, base):
    w = MainWindow(base, ecrans_a_la_demande=True)
    for i in range(w.ecrans.count()):
        w.ecrans.setCurrentIndex(i)
    w.ecrans.setCurrentWidget(w.bilan_view)
    base.insert_tx(_tx("plein", AUJOURDHUI, -60.0))
    w.refresh_all()
    w.ecrans.setCurrentWidget(w.ops_view)
    assert len(w.ops_view.transactions) == 2


def test_une_fenetre_du_bandeau_ouverte_suit_les_changements(qapp, base,
                                                            monkeypatch):
    w = MainWindow(base, ecrans_a_la_demande=True)
    vus = _compter(w, monkeypatch)
    monkeypatch.setattr(w.fenetre_regles, "isVisible", lambda: True)
    w.refresh_all()
    assert sorted(vus) == ["bilan_view", "rules_view"]


@pytest.mark.parametrize("apercu, action, vue", [
    ("ApercuOperations", "action_imprimer_operations", "ops_view"),
    ("ApercuBilan", "action_imprimer_bilan", "bilan_view")])
def test_imprimer_un_ecran_cache_le_met_a_jour(qapp, base, monkeypatch,
                                              apercu, action, vue):
    class Apercu:
        def __init__(self, *_a):
            pass

        def exec(self):
            return 0
    monkeypatch.setattr(module_fenetre, apercu, Apercu)
    w = MainWindow(base, ecrans_a_la_demande=True)
    w.ecrans.setCurrentWidget(w.ops_view)
    w.ecrans.setCurrentWidget(w.budget_view)
    base.insert_tx(_tx("plein", AUJOURDHUI, -60.0))
    w.refresh_all()
    vus = _compter(w, monkeypatch)
    getattr(w, action)()
    assert vus == [vue]
    getattr(w, action)()                    # rien n'a changé : pas deux fois
    assert vus == [vue]


# ── E4 : libellés reçus par une fusion ─────────────────────────────────────
def test_les_libelles_fusionnes_servent_tout_de_suite(qapp, base, tmp_path,
                                                     monkeypatch):
    autre = Database(str(tmp_path / "autre.db"))
    autre.set_alias_libelles({"SOCIETE EXEMPLE": "Boutique Test"})
    fichier = str(tmp_path / "export.json")
    write_sync_file(autre, fichier)
    autre.conn.close()
    monkeypatch.setattr(module_fenetre.QFileDialog, "getOpenFileName",
                        lambda *a, **k: (fichier, ""))
    monkeypatch.setattr(module_fenetre, "confirmer", lambda *a, **k: True)
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    charger_alias({})
    try:
        w = MainWindow(base)
        w.action_import_json()
        assert base.get_alias_libelles() == {"SOCIETE EXEMPLE": "Boutique Test"}
        assert clean_libelle("SOCIETE EXEMPLE") == "Boutique Test"
    finally:
        charger_alias({})


# ── E5 : guillemet jamais fermé dans un CSV ────────────────────────────────
ENTETE = "Date;Libellé;Montant\n"


def _importes(db):
    return sorted((t["date"], t["montant"]) for t in db.list_tx())


@pytest.mark.parametrize("lignes, attendu", [
    # Guillemet oublié au milieu du relevé.
    ('05/01/2026;"ACHAT UN;-10,00\n06/01/2026;ACHAT DEUX;-20,00\n'
     '07/01/2026;ACHAT TROIS;-30,00\n',
     [("2026-01-05", -10.0), ("2026-01-06", -20.0), ("2026-01-07", -30.0)]),
    # Sur la dernière ligne.
    ('05/01/2026;ACHAT UN;-10,00\n06/01/2026;"ACHAT DEUX;-20,00\n',
     [("2026-01-05", -10.0), ("2026-01-06", -20.0)]),
    # Suivi d'une ligne qui, elle, a de vrais guillemets.
    ('05/01/2026;"ACHAT UN;-10,00\n06/01/2026;"ACHAT\nDEUX";-20,00\n',
     [("2026-01-05", -10.0), ("2026-01-06", -20.0)]),
])
def test_un_guillemet_oublie_n_avale_pas_les_lignes(tmp_path, lignes, attendu):
    db = Database(str(tmp_path / "comptes.db"))
    resultat = import_csv_text(ENTETE + lignes, db)
    assert _importes(db) == attendu
    assert resultat.importees == len(attendu) and resultat.illisibles == 0
    db.conn.close()


@pytest.mark.parametrize("texte", [
    'Date;"Libellé";Montant\n05/01/2026;"PRELEVEMENT\nSFR ; ref 05/01/2026\n'
    'MANDAT ""X""";-10,00\n06/01/2026;ACHAT "SOLDE" 12";-20,00\n',
    '"Date";"Débit\neuros";"x"\n"05/01/2026";"1";""\n;;\n"";"";"a;b"\n',
    'Date;Libellé;Montant\n05/01/2026;"A"B;-1\n06/01/2026;"";-2\n',
])
def test_un_releve_sain_se_lit_comme_avant(texte):
    lignes = [ln for ln in texte.splitlines() if ln.strip()]
    assert (csv_import.lire_rangees(lignes, ";")
            == list(csv.reader(io.StringIO("\n".join(lignes)), delimiter=";")))
