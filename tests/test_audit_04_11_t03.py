"""T03 de l'audit indépendant du 04-11-2026 : l'export vers une autre
installation doit emporter aussi les correspondances de libellés, les
catégories masquées et l'encours carte annoncé par le relevé.

Règle choisie par l'utilisateur : « ne rien écraser ».
- les correspondances du fichier s'ajoutent, celles du poste restent ;
- les catégories masquées du fichier ne s'appliquent que si le poste n'en
  masque aucune ;
- pour l'encours, le relevé le plus récent l'emporte, compte par compte.
Les anciens fichiers, sans cette partie, restent acceptés.
"""
import json

from comptesbudget.csv_import import encours_carte_annonce
from comptesbudget.database import Database
from comptesbudget.sync import db_snapshot, merge_remote_into_db, verifier_export

# Valeurs inventées et rondes.
LOT_ANCIEN = {"montant": -100.0, "debit": "2026-09-30", "releve": "2026-09-01"}
LOT_RECENT = {"montant": -200.0, "debit": "2026-10-30", "releve": "2026-10-01"}


def _cle_encours(compte_id):
    return f"encours_carte_annonce|{compte_id}"


def _poste_d_origine(tmp_path):
    """Une base avec les trois réglages, et son export."""
    db = Database(str(tmp_path / "origine.db"))
    db.set_alias_libelles({"PRLV EXEMPLE": "Fournisseur exemple"})
    db.set_categories_masquees(["Animaux", "Enfants"])
    db.set_setting(_cle_encours(db.compte_id), json.dumps(LOT_RECENT))
    return db, db_snapshot(db)


def _base_neuve(tmp_path, nom="neuve.db"):
    return Database(str(tmp_path / nom))


# ── Base neuve : tout arrive ──────────────────────────────────────────

def test_base_neuve_recoit_les_trois_reglages(tmp_path):
    origine, export = _poste_d_origine(tmp_path)
    neuve = _base_neuve(tmp_path)
    merge_remote_into_db(neuve, export)

    assert neuve.get_alias_libelles() == {"PRLV EXEMPLE": "Fournisseur exemple"}
    assert neuve.categories_masquees() == ["Animaux", "Enfants"]
    # L'encours appartient au compte d'origine, rétabli dans la base neuve.
    neuve.set_compte_courant(origine.compte_id)
    assert encours_carte_annonce(neuve) == LOT_RECENT


def test_l_export_passe_par_un_fichier(tmp_path):
    """Aller-retour complet par le fichier JSON, comme dans l'appli."""
    from comptesbudget.sync import read_sync_file, write_sync_file
    origine, _ = _poste_d_origine(tmp_path)
    chemin = str(tmp_path / "export.json")
    write_sync_file(origine, chemin)
    neuve = _base_neuve(tmp_path)
    merge_remote_into_db(neuve, read_sync_file(chemin))
    assert neuve.get_alias_libelles() == {"PRLV EXEMPLE": "Fournisseur exemple"}


# ── Règle « ne rien écraser » ─────────────────────────────────────────

def test_correspondances_ajoutees_sans_remplacer_celles_du_poste(tmp_path):
    _, export = _poste_d_origine(tmp_path)
    export["reglages_partages"]["alias_libelles"]["CB AUTRE"] = "Autre nom"
    poste = _base_neuve(tmp_path)
    poste.set_alias_libelles({"PRLV EXEMPLE": "Nom choisi ici"})
    merge_remote_into_db(poste, export)
    assert poste.get_alias_libelles() == {"PRLV EXEMPLE": "Nom choisi ici",
                                          "CB AUTRE": "Autre nom"}


def test_categories_masquees_du_poste_gardees(tmp_path):
    _, export = _poste_d_origine(tmp_path)
    poste = _base_neuve(tmp_path)
    poste.set_categories_masquees(["Épargne"])
    merge_remote_into_db(poste, export)
    assert poste.categories_masquees() == ["Épargne"]


def test_encours_le_releve_le_plus_recent_l_emporte(tmp_path):
    origine, export = _poste_d_origine(tmp_path)        # fichier : récent
    merge_remote_into_db(_base_neuve(tmp_path, "a.db"), export)

    # Poste qui connaît un relevé plus ancien : il prend celui du fichier.
    poste = Database(str(tmp_path / "a.db"))
    poste.set_compte_courant(origine.compte_id)
    poste.set_setting(_cle_encours(origine.compte_id), json.dumps(LOT_ANCIEN))
    merge_remote_into_db(poste, export)
    assert encours_carte_annonce(poste) == LOT_RECENT

    # Fichier plus ancien que le poste : le poste garde le sien.
    export["reglages_partages"]["encours_carte_annonce"][
        origine.compte_id] = LOT_ANCIEN
    poste.set_setting(_cle_encours(origine.compte_id), json.dumps(LOT_RECENT))
    merge_remote_into_db(poste, export)
    assert encours_carte_annonce(poste) == LOT_RECENT


def test_encours_d_un_compte_inconnu_ignore(tmp_path):
    _, export = _poste_d_origine(tmp_path)
    export["reglages_partages"]["encours_carte_annonce"] = {
        "compte-qui-n-existe-pas": LOT_RECENT}
    poste = _base_neuve(tmp_path)
    merge_remote_into_db(poste, export)
    assert poste.get_setting(_cle_encours("compte-qui-n-existe-pas"), "") == ""


# ── Ce qui reste propre au poste ──────────────────────────────────────

def test_preferences_locales_pas_exportees(tmp_path):
    origine, _ = _poste_d_origine(tmp_path)
    origine.set_setting("apparence/theme", "sombre")
    export = db_snapshot(origine)
    texte = json.dumps(export)
    assert "apparence/theme" not in texte
    assert "sombre" not in texte


# ── Compatibilité et fichiers abîmés ──────────────────────────────────

def test_ancien_export_sans_la_partie_accepte(tmp_path):
    _, export = _poste_d_origine(tmp_path)
    del export["reglages_partages"]
    poste = _base_neuve(tmp_path)
    poste.set_alias_libelles({"PRLV EXEMPLE": "Nom choisi ici"})
    merge_remote_into_db(poste, export)
    assert poste.get_alias_libelles() == {"PRLV EXEMPLE": "Nom choisi ici"}


def test_partie_abimee_refusee_avant_ecriture(tmp_path):
    _, export = _poste_d_origine(tmp_path)
    for abime in ("texte", {"alias_libelles": ["pas", "un", "dict"]},
                  {"categories_masquees": "Animaux"},
                  {"encours_carte_annonce": {"c": {"montant": "beaucoup"}}},
                  {"encours_carte_annonce": {"c": {"montant": float("inf")}}}):
        export["reglages_partages"] = abime
        assert verifier_export(export) is not None, abime
