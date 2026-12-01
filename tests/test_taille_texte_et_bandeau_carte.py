"""Audit design du 30/10/2026 : la taille du texte se règle, et le bandeau de
la carte ne se contredit plus (« prélèvement le 04/11 » au-dessus de
« Prochain prélèvement 0,00 € »)."""
import os
import re
from datetime import date, timedelta

import pytest
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QLabel

from comptesbudget import app, theme
from comptesbudget.database import Database
from comptesbudget.ui.dialogs import SettingsDialog
from comptesbudget.ui.main_window import MainWindow
from comptesbudget.utils import fmt_date_fr, fmt_euro


@pytest.fixture
def reglages(tmp_path):
    return QSettings(str(tmp_path / "r.ini"), QSettings.IniFormat)


# ── Le réglage ──────────────────────────────────────────────────────────────

def test_taille_normale_par_defaut(reglages):
    assert theme.lire_taille(reglages) == "normale"


@pytest.mark.parametrize("abimee", ["énorme", 3, ["grande"]])
def test_taille_abimee_revient_a_la_normale(reglages, abimee):
    reglages.setValue(theme.CLE_TAILLE, abimee)
    assert theme.lire_taille(reglages) == "normale"


def test_taille_enregistree_puis_relue(reglages):
    assert theme.enregistrer_taille("tres_grande", reglages)
    assert theme.lire_taille(reglages) == "tres_grande"
    assert not theme.enregistrer_taille("énorme", reglages)
    assert theme.lire_taille(reglages) == "tres_grande"


def test_tailles_croissantes():
    facteurs = [f for _nom, f in theme.TAILLES.values()]
    assert facteurs[0] == 1.0 and facteurs == sorted(set(facteurs))


def test_seules_les_tailles_qui_tiennent_sont_proposees():
    assert theme.tailles_qui_tiennent(1032, 1920) == tuple(theme.TAILLES)
    assert theme.tailles_qui_tiennent(1032, 1280) == ("normale", "grande")
    # La normale reste toujours possible, même sur un tout petit écran.
    assert theme.tailles_qui_tiennent(1032, 800) == ("normale",)


def test_largeur_reelle_de_l_ecran_comptee_avec_le_zoom_en_cours():
    """Déjà en « Très grande », l'écran paraît plus étroit à Qt : sa vraie
    largeur compte, sinon on ne pourrait plus y revenir."""
    assert "tres_grande" in theme.tailles_qui_tiennent(1032, 1477 * 1.3)


# ── L'application au démarrage ──────────────────────────────────────────────

def test_zoom_pose_avant_le_demarrage_de_qt(monkeypatch):
    monkeypatch.delenv("QT_SCALE_FACTOR", raising=False)
    app.appliquer_taille("grande")
    assert os.environ["QT_SCALE_FACTOR"] == "1.15"
    assert theme.facteur_en_cours() == 1.15


def test_taille_normale_ne_touche_a_rien(monkeypatch):
    monkeypatch.delenv("QT_SCALE_FACTOR", raising=False)
    app.appliquer_taille("normale")
    assert "QT_SCALE_FACTOR" not in os.environ
    assert theme.facteur_en_cours() == 1.0


def test_reglage_du_systeme_respecte(monkeypatch):
    monkeypatch.setenv("QT_SCALE_FACTOR", "2")
    app.appliquer_taille("grande")
    assert os.environ["QT_SCALE_FACTOR"] == "2"


def test_facteur_illisible(monkeypatch):
    monkeypatch.setenv("QT_SCALE_FACTOR", "abc")
    assert theme.facteur_en_cours() == 1.0


def test_taille_lue_avant_la_creation_de_qt():
    with open(app.__file__, encoding="utf-8") as f:
        source = f.read()
    corps = source[source.index("def main():"):]
    assert corps.index("appliquer_taille(") < corps.index("QApplication(sys.argv)")


# ── La fenêtre Paramètres ───────────────────────────────────────────────────

def test_parametres_proposent_la_taille(qapp):
    dlg = SettingsDialog(None, "2026-01-01", 0.0, "Compte",
                         taille_actuelle="grande")
    assert dlg.taille_choisie() == "grande"
    dlg.radios_taille["tres_grande"].setChecked(True)
    assert dlg.taille_choisie() == "tres_grande"


def test_taille_impossible_grisee_et_expliquee(qapp):
    dlg = SettingsDialog(None, "2026-01-01", 0.0, "Compte",
                         tailles_possibles=("normale", "grande"))
    trop = dlg.radios_taille["tres_grande"]
    assert not trop.isEnabled()
    assert "écran" in trop.toolTip()
    assert dlg.radios_taille["grande"].isEnabled()


def test_changer_la_taille_compte_comme_une_saisie(qapp):
    dlg = SettingsDialog(None, "2026-01-01", 0.0, "Compte")
    avant = dlg._etat_saisie()
    dlg.radios_taille["grande"].setChecked(True)
    assert dlg._etat_saisie() != avant


# ── Le bandeau de la carte ──────────────────────────────────────────────────

def _carte(i, achat, debit, montant, pointee):
    return {"id": f"c{i}", "date": achat.isoformat(),
            "date_valeur": debit.isoformat(), "libelle": f"ACHAT {i}",
            "libelle_op": f"ACHAT {i}", "reference": "",
            "type": "Carte bancaire", "categorie": "Loisirs", "sous_cat": "",
            "info": "", "montant": montant, "pointee": pointee}


def _sans_balises(texte: str) -> str:
    """Le titre du bandeau est en texte enrichi (montant agrandi) : on lit
    ses mots sans la mise en forme."""
    return re.sub(r"<[^>]+>", "", texte.replace("<br>", " "))


def test_le_titre_du_bandeau_donne_le_vrai_montant(tmp_path, monkeypatch, qapp):
    monkeypatch.setattr(MainWindow, "_premier_lancement", lambda self: None)
    db = Database(str(tmp_path / "comptes.db"))
    aujourdhui = date.today()
    debit = aujourdhui + timedelta(days=10)
    db.set_solde_initial(1000, (aujourdhui - timedelta(days=200)).isoformat())
    db.insert_tx(_carte(1, aujourdhui - timedelta(days=60),
                        aujourdhui - timedelta(days=40), -10.0, 1))
    db.insert_tx(_carte(2, aujourdhui - timedelta(days=2), debit, -602.03, 0))
    w = MainWindow(db)
    vue = w.bilan_view
    vue.refresh()

    titre = _sans_balises(vue.cb_title.text())
    assert f"{fmt_euro(602.03)} prévus le {fmt_date_fr(debit.isoformat())}" in titre
    # Rien d'annoncé par la banque : pas de « dont 0,00 € ».
    assert "dont" not in titre
    assert titre.startswith("💳 ENCOURS CARTE BANCAIRE")
    # Le chiffre de la banque reste, sous un nom qui ne se contredit plus.
    assert vue.cb_courant.text() == fmt_euro(0.0)
    textes = [e.text() for e in vue.cb_banner.findChildren(QLabel)]
    assert "Déjà annoncé par la banque" in textes
    assert "Prochain prélèvement" not in textes
    db.conn.close()


def test_le_titre_distingue_le_prevu_de_ce_que_la_banque_annonce(
        tmp_path, monkeypatch, qapp):
    """Les achats non pointés peuvent glisser au prélèvement suivant : le
    titre ne doit pas les présenter comme certains (relecture du 31/10/2026 :
    « 170,00 € à prélever » pour 120,00 € rattachés)."""
    monkeypatch.setattr(MainWindow, "_premier_lancement", lambda self: None)
    db = Database(str(tmp_path / "comptes.db"))
    aujourdhui = date.today()
    debit = aujourdhui + timedelta(days=10)
    db.set_solde_initial(1000, (aujourdhui - timedelta(days=200)).isoformat())
    db.insert_tx(_carte(1, aujourdhui - timedelta(days=60),
                        aujourdhui - timedelta(days=40), -10.0, 1))
    db.insert_tx(_carte(2, aujourdhui - timedelta(days=3), debit, -120.0, 1))
    db.insert_tx(_carte(3, aujourdhui - timedelta(days=2), debit, -50.0, 0))
    w = MainWindow(db)
    vue = w.bilan_view
    vue.refresh()

    titre = _sans_balises(vue.cb_title.text())
    assert (f"{fmt_euro(170.0)} prévus le {fmt_date_fr(debit.isoformat())}, "
            f"dont {fmt_euro(120.0)} déjà annoncés par la banque") in titre
    assert "à prélever" not in titre
    db.conn.close()


def test_le_montant_prevu_du_titre_est_ecrit_en_grand(
        tmp_path, monkeypatch, qapp):
    """Le montant prévu au prochain prélèvement est le vrai chiffre à
    débiter : il doit se voir autant que les chiffres des blocs (demande
    de l'auteur du 19-11-2026)."""
    monkeypatch.setattr(MainWindow, "_premier_lancement", lambda self: None)
    db = Database(str(tmp_path / "comptes.db"))
    aujourdhui = date.today()
    debit = aujourdhui + timedelta(days=10)
    db.set_solde_initial(1000, (aujourdhui - timedelta(days=200)).isoformat())
    db.insert_tx(_carte(1, aujourdhui - timedelta(days=60),
                        aujourdhui - timedelta(days=40), -10.0, 1))
    db.insert_tx(_carte(2, aujourdhui - timedelta(days=2), debit, -100.0, 0))
    w = MainWindow(db)
    vue = w.bilan_view
    vue.refresh()
    titre = vue.cb_title.text()
    # Seul sur sa ligne, entre le nom du bandeau et « prévus le … ».
    assert re.search(r"BANCAIRE<br>\s*<span[^>]*font-size:\s*12pt[^>]*>"
                     + re.escape(fmt_euro(100.0)) + r"</span><br>\s*prévus le",
                     titre)
    db.conn.close()
