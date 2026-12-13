"""À l'ouverture, Pécule signale les échéances du mois pas encore enregistrées.

Demande d'un utilisateur (01/11/2026) : ne plus avoir à penser au bouton
« 📅 Générer les échéances du mois ». Rien ne s'enregistre tout seul : Pécule
annonce combien il en manque et ouvre, sur un clic, l'assistant habituel où
l'on voit et coche chaque ligne avant de la créer. Le message ne revient pas
dans le même mois, et jamais chez qui n'a pas de Prévisionnel.
"""
from datetime import date

from comptesbudget.database import Database
from comptesbudget.ui.echeances_ouverture import (
    CLE_ECHEANCES_PROPOSEES, a_enregistrer, doit_proposer, noter_proposition,
    texte_proposition,
)

AUJ = date(2026, 11, 3)


def _rec(**kw):
    base = {"id": "box", "libelle": "BOX INTERNET", "montant": -30.0,
            "categorie": "Logement", "sous_cat": "Internet", "type": "Prelevement",
            "frequency": "monthly", "day_of_month": 20,
            "start_date": "2026-09-20", "end_date": None, "actif": 1}
    base.update(kw)
    return base


def _tx(**kw):
    base = {"id": "t1", "date": "2026-11-20", "date_valeur": "2026-11-20",
            "libelle": "BOX INTERNET", "libelle_op": "BOX INTERNET",
            "reference": "", "type": "Prelevement", "categorie": "Logement",
            "sous_cat": "Internet", "info": "", "montant": -30.0, "pointee": 0,
            "prevue": 1}
    base.update(kw)
    return base


def _db(tmp_path, nom="e.db"):
    return Database(str(tmp_path / nom))


# ── Le calcul ────────────────────────────────────────────────────────────

def test_une_echeance_non_enregistree_est_signalee(tmp_path):
    db = _db(tmp_path)
    db.insert_recurring(_rec())
    assert [e["libelle"] for e in a_enregistrer(db, AUJ)] == ["BOX INTERNET"]
    assert doit_proposer(db, AUJ)


def test_sans_previsionnel_rien_n_est_propose(tmp_path):
    """Pécule a d'autres utilisateurs : qui ne se sert pas du Prévisionnel ne
    doit jamais voir ce message."""
    assert not doit_proposer(_db(tmp_path), AUJ)


def test_echeance_deja_enregistree_n_est_pas_comptee(tmp_path):
    db = _db(tmp_path)
    db.insert_recurring(_rec())
    db.insert_tx(_tx())
    assert a_enregistrer(db, AUJ) == []
    assert not doit_proposer(db, AUJ)


def test_echeance_sautee_n_est_pas_comptee(tmp_path):
    db = _db(tmp_path)
    db.insert_recurring(_rec())
    db.sauter_echeance("box", "2026-11-20")
    assert not doit_proposer(db, AUJ)


def test_une_seule_fois_par_mois(tmp_path):
    db = _db(tmp_path)
    db.insert_recurring(_rec())
    noter_proposition(db, AUJ)
    assert not doit_proposer(db, date(2026, 11, 25))
    # Le mois suivant, la question revient.
    assert doit_proposer(db, date(2026, 12, 2))


def test_chaque_compte_a_sa_propre_question(tmp_path):
    """Les échéances appartiennent au compte de travail : la question posée
    pour l'un ne vaut pas pour l'autre."""
    db = _db(tmp_path)
    db.insert_recurring(_rec())
    noter_proposition(db, AUJ)
    db.compte_id = db.add_compte("Livret")
    db.insert_recurring(_rec(id="loyer", libelle="LOYER", montant=-500.0))
    assert doit_proposer(db, AUJ)


def test_le_reglage_reste_hors_de_la_fusion(tmp_path):
    """Un réglage ordinaire rajeunit l'horodatage des réglages et ferait
    gagner ce poste lors d'une fusion : la clé doit être une clé « _meta_ »."""
    db = _db(tmp_path)
    db.insert_recurring(_rec())
    avant = db.get_setting("_meta_settings_updated_at")
    noter_proposition(db, AUJ)
    assert CLE_ECHEANCES_PROPOSEES.startswith("_meta_")
    assert db.get_setting("_meta_settings_updated_at") == avant


def test_le_texte_donne_le_nombre_et_les_lignes():
    ech = [{"date": "2026-11-05", "libelle": "LOYER", "montant": -500.0},
           {"date": "2026-11-20", "libelle": "BOX INTERNET", "montant": -30.0}]
    texte = texte_proposition(ech, "2026-11")
    assert "2 échéances" in texte
    assert "novembre 2026" in texte.lower()
    assert "LOYER" in texte and "BOX INTERNET" in texte


def test_le_texte_au_singulier():
    texte = texte_proposition(
        [{"date": "2026-11-20", "libelle": "BOX INTERNET", "montant": -30.0}],
        "2026-11")
    assert "<b>1 échéance</b>" in texte
    assert "n'est pas encore enregistrée" in texte


def test_une_longue_liste_est_abregee():
    ech = [{"date": f"2026-11-{j:02d}", "libelle": f"ECHEANCE {j}",
            "montant": -10.0} for j in range(1, 13)]
    texte = texte_proposition(ech, "2026-11")
    assert "ECHEANCE 1" in texte and "ECHEANCE 12" not in texte
    assert "et 4 autres" in texte


# ── À l'ouverture ────────────────────────────────────────────────────────

def _fenetre(tmp_path, monkeypatch):
    """Fenêtre principale sans les questions de premier lancement (base
    vide, solde de départ) : on ne teste ici que la suite."""
    from comptesbudget.ui.main_window import MainWindow
    monkeypatch.setattr(MainWindow, "_premier_lancement", lambda self: None)
    db = _db(tmp_path, "f.db")
    db.insert_recurring(_rec(start_date="2026-01-20"))
    fenetre = MainWindow(db)
    monkeypatch.setattr(MainWindow, "_maybe_prompt_reprise_donnees",
                        lambda self: False)
    monkeypatch.setattr(MainWindow, "_maybe_prompt_initial_setup",
                        lambda self: False)
    return fenetre


def test_l_ouverture_pose_la_question_et_pas_l_avis(qapp, tmp_path, monkeypatch):
    """Une seule boîte par ouverture : l'invitation « Votre avis » attend."""
    import comptesbudget.ui.main_window as module
    from comptesbudget.ui.main_window import MainWindow
    # La vraie fonction, gardée avant que la fenêtre de test ne la remplace.
    premier_lancement = MainWindow._premier_lancement
    fenetre = _fenetre(tmp_path, monkeypatch)
    appels = []
    monkeypatch.setattr(module, "proposer_echeances",
                        lambda f, db, auj: appels.append("echeances") or True)
    monkeypatch.setattr(module, "doit_inviter", lambda db, auj: True)
    monkeypatch.setattr(module, "inviter",
                        lambda f, db, auj: appels.append("avis"))
    premier_lancement(fenetre)
    assert appels == ["echeances"]
    fenetre.close()


def test_voir_et_creer_ouvre_l_assistant_du_previsionnel(qapp, tmp_path,
                                                        monkeypatch):
    """Le bouton ne crée rien lui-même : il ouvre l'assistant habituel, où
    chaque ligne se voit et se coche."""
    from PySide6.QtWidgets import QMessageBox
    from comptesbudget.ui.echeances_ouverture import proposer_echeances
    fenetre = _fenetre(tmp_path, monkeypatch)
    ouvert = []
    monkeypatch.setattr(fenetre.prev_view, "_generer_mois",
                        lambda: ouvert.append(True))

    def cliquer_premier(boite):
        boite.buttons()  # les boutons existent
        bouton = next(b for b in boite.buttons()
                      if boite.buttonRole(b) == QMessageBox.AcceptRole)
        bouton.click()
        return 0
    monkeypatch.setattr(QMessageBox, "exec", cliquer_premier)
    assert proposer_echeances(fenetre, fenetre.db, date.today())
    assert ouvert == [True]
    assert fenetre.ecrans.currentWidget() is fenetre.prev_view
    assert not doit_proposer(fenetre.db, date.today())
    fenetre.close()


def test_plus_tard_ne_cree_rien(qapp, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    from comptesbudget.ui.echeances_ouverture import proposer_echeances
    fenetre = _fenetre(tmp_path, monkeypatch)
    ouvert = []
    monkeypatch.setattr(fenetre.prev_view, "_generer_mois",
                        lambda: ouvert.append(True))
    monkeypatch.setattr(QMessageBox, "exec", lambda self: 0)
    nb_avant = len(fenetre.db.list_tx())
    proposer_echeances(fenetre, fenetre.db, date.today())
    assert ouvert == []
    assert len(fenetre.db.list_tx()) == nb_avant
    # Noté quand même : la question ne revient pas avant le mois prochain.
    assert not doit_proposer(fenetre.db, date.today())
    fenetre.close()
