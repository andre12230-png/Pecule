"""Le correcteur d'orthographe français (module orthographe.py, sans Qt).

Le correcteur est FACULTATIF : il s'appuie sur le module pyspellchecker,
qui exige Python 3.10, alors que Pécule promet de marcher dès Python 3.9.
Sans ce module, rien ne doit être signalé et rien ne doit planter.

Toutes les phrases sont inventées. Les fichiers de mots personnels sont
écrits dans un dossier temporaire, jamais à côté de la vraie base.
"""
import time

import pytest

from comptesbudget import orthographe
from comptesbudget.orthographe import Correcteur


# Les tests qui ont besoin du vrai dictionnaire sont sautés s'il manque.
avec_dictionnaire = pytest.mark.skipif(
    not orthographe.disponible(),
    reason="module pyspellchecker absent (Python < 3.10 ou pas installé)")


def _mots_signales(correcteur, texte):
    """Les mots signalés, lus dans le texte grâce aux positions rendues."""
    return [texte[debut:debut + longueur]
            for debut, longueur in correcteur.fautes(texte)]


@pytest.fixture
def correcteur(tmp_path):
    return Correcteur(str(tmp_path / "mots-perso.txt"))


# --- Ce qui doit passer sans être signalé -----------------------------------

@avec_dictionnaire
@pytest.mark.parametrize("phrase", [
    "Prélèvement de l'échéance du prêt immobilier",
    "Remboursement partiel par la mutuelle après la consultation",
    "Virement reçu pour le loyer du mois de février",
    "Chèque déposé à la banque, en attente d'encaissement",
    "Abonnement annulé, il faudra vérifier le prochain relevé",
])
def test_phrase_correcte_rien_n_est_signale(correcteur, phrase):
    assert correcteur.fautes(phrase) == []


@avec_dictionnaire
def test_la_lettre_oe_collee_est_acceptee(correcteur):
    # Le dictionnaire connaît « soeur » mais pas « sœur » (essai du 05-11).
    assert correcteur.fautes("Cadeau pour ma sœur et son cœur d'or") == []


@avec_dictionnaire
def test_apostrophe_droite_ou_typographique(correcteur):
    assert correcteur.fautes("Paiement de l'échéance") == []
    assert correcteur.fautes("Paiement de l’échéance") == []


@avec_dictionnaire
def test_mots_composes_avec_trait_d_union(correcteur):
    assert correcteur.fautes("Trop-perçu remboursé, c'est-à-dire réglé") == []


@avec_dictionnaire
@pytest.mark.parametrize("texte", [
    "Payé 45,90 € le 12/03",        # nombres, montants, dates
    "Facture EDF et SNCF",          # sigles en majuscules
    "Achat iPhone chez McDo",       # marques avec une majuscule au milieu
    "Rendez-vous à 12h30, 2ème étage",  # mots collés à un chiffre
    "Vu le dr X, ok",               # mots d'une ou deux lettres
])
def test_ce_qui_n_est_jamais_verifie(correcteur, texte):
    assert correcteur.fautes(texte) == []


# --- Ce qui doit être signalé, au bon endroit -------------------------------

@avec_dictionnaire
def test_une_faute_est_signalee_a_sa_place(correcteur):
    texte = "Remboursemnt de la mutuelle"
    assert correcteur.fautes(texte) == [(0, 12)]


@avec_dictionnaire
def test_seul_le_mot_apres_l_apostrophe_est_signale(correcteur):
    assert _mots_signales(correcteur, "Paiement de l'echeance") == ["echeance"]


@avec_dictionnaire
def test_plusieurs_fautes_dans_l_ordre(correcteur):
    texte = "Factur de la banqe pour le garagite"
    assert _mots_signales(correcteur, texte) == ["Factur", "banqe", "garagite"]


@avec_dictionnaire
def test_majuscule_en_debut_de_mot_ne_dispense_pas(correcteur):
    # Seule une majuscule AU MILIEU du mot fait penser à une marque.
    assert _mots_signales(correcteur, "Banqe fermée") == ["Banqe"]


# --- Suggestions ------------------------------------------------------------

@avec_dictionnaire
def test_suggestions_contiennent_le_bon_mot(correcteur):
    assert "banque" in correcteur.suggestions("banqe")
    assert correcteur.suggestions("remboursemnt")[0] == "remboursement"


@avec_dictionnaire
def test_suggestions_gardent_la_majuscule(correcteur):
    assert "Banque" in correcteur.suggestions("Banqe")


@avec_dictionnaire
def test_cinq_suggestions_au_plus(correcteur):
    assert len(correcteur.suggestions("lait", 5)) <= 5
    assert len(correcteur.suggestions("banqe", 1)) == 1


@avec_dictionnaire
def test_pas_de_suggestion_pour_un_charabia(correcteur):
    assert correcteur.suggestions("zzqxwkt") == []


# --- Dictionnaire personnel -------------------------------------------------

@avec_dictionnaire
def test_ajouter_au_dictionnaire_est_retenu_dans_le_fichier(tmp_path):
    chemin = tmp_path / "mots-perso.txt"
    c = Correcteur(str(chemin))
    assert _mots_signales(c, "Courses chez Brioval") == ["Brioval"]
    c.ajouter_au_dictionnaire("Brioval")
    assert c.fautes("Courses chez Brioval") == []
    # Un nouveau correcteur (prochain lancement) relit le fichier.
    assert Correcteur(str(chemin)).fautes("Courses chez brioval") == []
    contenu = chemin.read_text(encoding="utf-8")
    assert "brioval" in contenu.splitlines()


@avec_dictionnaire
def test_ajouter_deux_fois_ne_cree_pas_de_doublon(tmp_path):
    chemin = tmp_path / "mots-perso.txt"
    c = Correcteur(str(chemin))
    c.ajouter_au_dictionnaire("Brioval")
    c.ajouter_au_dictionnaire("BRIOVAL")
    mots = [ligne for ligne in chemin.read_text(encoding="utf-8").splitlines()
            if ligne and not ligne.startswith("#")]
    assert mots == ["brioval"]


@avec_dictionnaire
def test_ignorer_ne_vaut_que_pour_la_session(tmp_path):
    chemin = tmp_path / "mots-perso.txt"
    c = Correcteur(str(chemin))
    c.ignorer("Brioval")
    assert c.fautes("Chez Brioval") == []
    assert not chemin.exists()
    assert _mots_signales(Correcteur(str(chemin)), "Chez Brioval") == ["Brioval"]


@avec_dictionnaire
def test_mots_connus_tires_des_libelles(correcteur):
    # Les mots déjà présents dans les libellés et catégories de l'utilisateur
    # ne sont pas soulignés (noms de magasins, de villes...).
    correcteur.ajouter_mots_connus(["CB BRIOVAL Zorbec 12/03", "Maison Lavandou"])
    assert correcteur.fautes("Courses Brioval à Zorbec") == []


def test_fichier_absent_n_est_pas_une_erreur(tmp_path):
    c = Correcteur(str(tmp_path / "pas-encore-cree.txt"))
    c.fautes("Bonjour")   # ne doit rien lever


def test_fichier_illisible_n_est_pas_ecrase(tmp_path):
    """Un fichier qu'on n'a pas pu lire ne doit pas être remplacé par une
    liste vide au premier ajout : ce serait perdre les mots de l'utilisateur."""
    chemin = tmp_path / "mots-perso.txt"
    chemin.mkdir()                      # un dossier à la place du fichier
    c = Correcteur(str(chemin))
    with pytest.raises(OSError):
        c.ajouter_au_dictionnaire("Brioval")
    assert chemin.is_dir()
    # Le mot reste accepté pour la session.
    if orthographe.disponible():
        assert c.fautes("Chez Brioval") == []


# --- Sans le module pyspellchecker ------------------------------------------

def test_sans_le_module_rien_n_est_signale_et_rien_ne_plante(tmp_path, monkeypatch):
    monkeypatch.setattr(orthographe, "_charger_dictionnaire", lambda: None)
    c = Correcteur(str(tmp_path / "mots-perso.txt"))
    assert c.est_disponible is False
    assert c.fautes("Remboursemnt de la banqe") == []
    assert c.suggestions("banqe") == []
    c.ajouter_mots_connus(["Libellé"])
    c.ignorer("banqe")


# --- Le dictionnaire est emporté dans l'exe ---------------------------------

@pytest.mark.parametrize("script", ["Construire-Exe.bat",
                                    "outils/construire_linux.sh"])
def test_les_constructions_emportent_le_dictionnaire(script):
    """Sans --collect-data, PyInstaller n'emporte pas les dictionnaires
    (fichiers .json.gz) : l'exe se lancerait, mais le correcteur se tairait
    sans rien dire."""
    import os
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(racine, script), encoding="utf-8") as f:
        assert "--collect-data spellchecker" in f.read()


# --- Rapidité : le soulignement suit la frappe ------------------------------

@avec_dictionnaire
def test_verifier_une_note_entiere_est_rapide(correcteur):
    note = ("Remboursemnt partiel de la mutuelle après la consultation du "
            "mois de février, en attente du prochain relevé de la banqe ; "
            "penser à vérifier l'échéance du prêt et le trop-perçu. Fin.")
    assert len(note) <= 200
    debut = time.perf_counter()
    for _ in range(20):
        correcteur.fautes(note)
    assert (time.perf_counter() - debut) / 20 < 0.02
