"""L'import d'un CSV garde un nom de catégorie que la base emploie déjà
(contrôle à la main du 16-12-2026 : « Banque » devenait « Banque et
assurances »). Montants inventés.
"""
from comptesbudget.csv_import import import_csv_text
from comptesbudget.database import Database

RELEVE = ("Date;Libellé;Montant;Catégorie\n"
          "05/03/2026;Frais de dossier;-10,00;Banque\n"
          "06/03/2026;Contrat habitation;-20,00;assurances\n")


def _importer(db):
    import_csv_text(RELEVE, db)
    return {t["libelle"].lower(): t["categorie"]
            for t in (dict(r) for r in db.list_tx())}


def test_l_import_garde_la_categorie_deja_employee(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx({
        "id": "a", "date": "2026-01-05", "date_valeur": "2026-01-05",
        "libelle": "Ancienne", "libelle_op": "", "reference": "", "type": "",
        "categorie": "Banque", "sous_cat": "", "info": "", "montant": -5.0,
        "pointee": 1})
    categories = _importer(db)
    assert categories["frais de dossier"] == "Banque"
    # Inconnue de la base : ramenée au nom habituel, comme avant.
    assert categories["contrat habitation"] == "Banque et assurances"


def test_base_vide_les_noms_sont_normalises_comme_avant(tmp_path):
    categories = _importer(Database(str(tmp_path / "t.db")))
    assert categories["frais de dossier"] == "Banque et assurances"
