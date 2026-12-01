"""Tests de l'import des relevés CSV (parsing + bout en bout)."""
import pytest

from comptesbudget.csv_import import (
    diagnostiquer_releve, import_csv, parse_french_amount, parse_french_date,
)
from comptesbudget.database import Database


def test_parse_french_amount():
    assert parse_french_amount("1 234,56") == 1234.56
    assert parse_french_amount("-12,00") == -12.0
    assert parse_french_amount("+50,00") == 50.0
    assert parse_french_amount("") == 0.0
    assert parse_french_amount("abc") == 0.0


def test_parse_french_amount_ecritures_de_tableur():
    """Écritures refusées jusqu'à l'audit du 23/09/2026 : le point des
    milliers, le symbole €, l'espace fine insécable d'Excel. Ce sont les
    mêmes règles que pour un relevé QIF."""
    assert parse_french_amount("1.234,56") == 1234.56
    assert parse_french_amount("-1.234,56") == -1234.56
    assert parse_french_amount("-650,00 €") == -650.0
    assert parse_french_amount("1 234,56") == 1234.56
    assert parse_french_amount("1,234.56") == 1234.56
    assert parse_french_amount("-52.30") == -52.30


def test_import_csv_montants_avec_point_des_milliers(tmp_path):
    """Le loyer et le salaire, au-dessus de 1 000 €, étaient écartés comme
    « illisibles » : seul le pain entrait."""
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "milliers.csv",
               "Date;Libelle;Montant\n05/09/2026;LOYER;-1.234,56\n"
               "06/09/2026;SALAIRE;2.100,00 €\n07/09/2026;PAIN;-1,20\n")
    r = import_csv(p, db)
    assert r.illisibles == 0
    assert sorted(t["montant"] for t in db.list_tx()) == [-1234.56, -1.2, 2100.0]


def test_parse_french_date():
    assert parse_french_date("23/06/2026") == "2026-06-23"
    assert parse_french_date("") is None
    assert parse_french_date("2026-06-23") is None   # mauvais format → None


_CSV = """Date;Libelle;Montant
23/06/2026;HYPERMARCHE MARKET;-45,30
22/06/2026;SALAIRE JUIN;2000,00
"""


def _write_csv(tmp_path):
    p = tmp_path / "releve.csv"
    p.write_text(_CSV, encoding="utf-8")
    return str(p)


def test_import_csv_inserts(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    csv_path = _write_csv(tmp_path)
    imported, skipped, bad, _, _, _ = import_csv(csv_path, db)
    assert (imported, skipped, bad) == (2, 0, 0)
    rows = [dict(r) for r in db.list_tx()]
    assert len(rows) == 2
    montants = sorted(r["montant"] for r in rows)
    assert montants == [-45.30, 2000.00]


def test_import_csv_dedup_reimport(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    csv_path = _write_csv(tmp_path)
    import_csv(csv_path, db)
    # Réimport du même fichier : tout doit être ignoré comme doublon.
    imported, skipped, _, _, _, _ = import_csv(csv_path, db)
    assert imported == 0
    assert skipped == 2
    assert len(list(db.list_tx())) == 2


def _write(tmp_path, name, content):
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return str(p)


def test_reimport_apres_changement_de_majuscules(tmp_path):
    """Le nettoyage des libellés garde en capitales un sigle court SEULEMENT
    s'il était écrit en capitales (« SFX » mais « Sfx ») : une opération dont
    le libellé avait été renommé (harmonisation, correction à la main) n'était
    plus reconnue, et réimporter son relevé la doublait. 23 opérations d'une
    base réelle étaient dans ce cas, dont 16 sans référence bancaire
    (diagnostic du 01/10/2026, sur une copie)."""
    db = Database(str(tmp_path / "t.db"))
    releve = _write(tmp_path, "sigle.csv",
                    "Date;Libelle;Montant\n05/09/2026;SFX OUTILLAGE;-42,00\n")
    assert import_csv(releve, db)[0] == 1
    tx = next(iter(db.list_tx()))
    db.update_tx(tx["id"], {"libelle": "Sfx Outillage"})     # renommée
    imported, skipped, _, _, _, _ = import_csv(releve, db)
    assert (imported, skipped) == (0, 1)
    assert len(list(db.list_tx())) == 1


def test_reimport_d_une_operation_renommee(tmp_path):
    """Une opération importée puis RENOMMÉE (harmonisation, renommage en
    masse) garde le libellé de la banque dans libelle_op. Elle n'était plus
    reconnue à la réimportation de son relevé (568 opérations d'une base
    réelle exposées, diagnostic du 01/10/2026) : on la reconnaît aussi par ce
    libellé d'origine."""
    db = Database(str(tmp_path / "t.db"))
    releve = _write(tmp_path, "renommee.csv",
                    "Date;Libelle;Montant\n05/09/2026;PRLV SEPA SFX OUTILLAGE;-42,00\n")
    assert import_csv(releve, db)[0] == 1
    tx = next(iter(db.list_tx()))
    db.update_tx(tx["id"], {"libelle": "Atelier du coin"})   # renommée
    imported, skipped, _, _, _, _ = import_csv(releve, db)
    assert (imported, skipped) == (0, 1)
    assert len(list(db.list_tx())) == 1


def test_reimport_d_une_ancienne_operation_renommee(tmp_path):
    """Même cas, pour une opération importée par une version d'avant le
    16/09/2026 (identifiant sans le compte) : là, rien ne bloquait, la
    réimportation la doublait en silence."""
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx({"id": "2026-09-05|-42.00|Prlv SEPA SFX Outillage#0",
                  "date": "2026-09-05", "date_valeur": "2026-09-05",
                  "libelle": "Atelier du coin", "libelle_op": "PRLV SEPA SFX OUTILLAGE",
                  "reference": "", "type": "", "categorie": "Non classé",
                  "sous_cat": "", "info": "", "montant": -42.0, "pointee": 1})
    releve = _write(tmp_path, "ancienne.csv",
                    "Date;Libelle;Montant\n05/09/2026;PRLV SEPA SFX OUTILLAGE;-42,00\n")
    imported, skipped, _, _, _, _ = import_csv(releve, db)
    assert (imported, skipped) == (0, 1)
    assert len(list(db.list_tx())) == 1


def test_libelles_differents_restent_distincts(tmp_path):
    """La comparaison ignore les majuscules, pas les lettres : deux
    commerçants différents le même jour au même montant restent deux
    opérations."""
    db = Database(str(tmp_path / "t.db"))
    releve = _write(tmp_path, "deux.csv",
                    "Date;Libelle;Montant\n05/09/2026;SFX OUTILLAGE;-42,00\n"
                    "05/09/2026;SFY OUTILLAGE;-42,00\n")
    assert import_csv(releve, db)[0] == 2
    imported, skipped, _, _, _, _ = import_csv(releve, db)
    assert (imported, skipped) == (0, 2)
    assert len(list(db.list_tx())) == 2


def test_import_csv_dedup_plages_qui_se_chevauchent(tmp_path):
    # Régression : avec l'ancien ID basé sur la position de ligne, une opération
    # présente dans deux relevés à des positions différentes était réimportée.
    db = Database(str(tmp_path / "t.db"))
    a = _write(tmp_path, "a.csv",
               "Date;Libelle;Montant\n05/01/2026;Loyer;-800,00\n05/02/2026;Loyer;-800,00\n")
    b = _write(tmp_path, "b.csv",
               "Date;Libelle;Montant\n05/02/2026;Loyer;-800,00\n05/03/2026;Loyer;-800,00\n")
    assert import_csv(a, db) == (2, 0, 0, 0, 0, 0)
    # Le relevé B chevauche février : seul mars (nouveau) doit entrer.
    imported, skipped, _, _, _, _ = import_csv(b, db)
    assert (imported, skipped) == (1, 1)
    assert len(list(db.list_tx())) == 3


def test_import_csv_garde_vrais_doublons_du_meme_jour(tmp_path):
    # Deux opérations réellement identiques le même jour doivent toutes deux
    # être conservées (compteur d'occurrence), pas fusionnées en une seule.
    db = Database(str(tmp_path / "t.db"))
    csv_path = _write(tmp_path, "c.csv",
                      "Date;Libelle;Montant\n05/01/2026;Cafe;-2,50\n05/01/2026;Cafe;-2,50\n")
    assert import_csv(csv_path, db) == (2, 0, 0, 0, 0, 0)
    assert len(list(db.list_tx())) == 2


def test_import_csv_dedup_saisie_manuelle_sans_reference(tmp_path):
    # Régression (incident du 11/07/2026) : une opération saisie À LA MAIN
    # (sans référence bancaire, libellé harmonisé « Caisse Comp ») doit être
    # reconnue comme doublon quand le relevé apporte la même opération avec
    # une référence et un libellé brut « CAISSE COMP ».
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx({
        "id": "uuid-manuel", "date": "2026-06-01", "date_valeur": "2026-06-01",
        "libelle": "Caisse Comp", "libelle_op": "Caisse Comp", "reference": "",
        "type": "Virement", "categorie": "Revenus", "sous_cat": "", "info": "",
        "montant": 300.00, "pointee": 1,
    })
    p = _write(tmp_path, "r.csv",
               "Date;Libelle;Reference;Montant\n"
               "01/06/2026;CAISSE COMP;1234567A00000000;300,00\n")
    assert import_csv(p, db) == (0, 1, 0, 0, 0, 0)
    assert len(list(db.list_tx())) == 1


def test_import_csv_dedup_saisie_manuelle_libelle_different(tmp_path):
    # Incident du 14/07/2026 : saisie manuelle « Omnishop », relevé « CREDIPLUS »
    # (même opération, libellés incomparables). Face à une saisie manuelle,
    # même date + même montant suffisent — et le « x » de la banque pointe
    # la saisie manuelle.
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx({
        "id": "uuid-manuel", "date": "2026-07-03", "date_valeur": "2026-07-03",
        "libelle": "Omnishop", "libelle_op": "Omnishop", "reference": "",
        "type": "Carte bancaire", "categorie": "Shopping", "sous_cat": "",
        "info": "", "montant": -20.00, "pointee": 0,
    })
    p = _write(tmp_path, "r.csv",
               "Date;Libelle;Montant;Pointage operation\n"
               "03/07/2026;CREDIPLUS;-20,00;x\n")
    assert import_csv(p, db) == (0, 1, 0, 1, 0, 0)
    rows = [dict(r) for r in db.list_tx()]
    assert len(rows) == 1
    assert rows[0]["libelle"] == "Omnishop"    # la saisie de l'utilisateur reste
    assert rows[0]["pointee"] == 1           # ...et la banque l'a confirmée


def test_import_csv_date_montant_ne_vaut_que_pour_les_saisies_manuelles(tmp_path):
    # Deux opérations IMPORTÉES distinctes, même jour et même montant mais
    # libellés différents, restent deux opérations : la règle date+montant
    # ne s'applique que face aux saisies manuelles.
    db = Database(str(tmp_path / "t.db"))
    a = _write(tmp_path, "a.csv",
               "Date;Libelle;Montant\n05/01/2026;CAFE DU PORT;-2,50\n")
    b = _write(tmp_path, "b.csv",
               "Date;Libelle;Montant\n05/01/2026;BOULANGERIE SUD;-2,50\n")
    assert import_csv(a, db) == (1, 0, 0, 0, 0, 0)
    assert import_csv(b, db) == (1, 0, 0, 0, 0, 0)
    assert len(list(db.list_tx())) == 2


def test_import_csv_saisie_manuelle_ambigue_n_ecarte_aucune_ligne(tmp_path):
    # Une saisie manuelle face à PLUSIEURS lignes du relevé au même jour et au
    # même montant : impossible de savoir laquelle elle représente. On importe
    # alors tout — perdre une vraie dépense du relevé serait pire qu'afficher
    # un doublon, que l'outil « Doublons » sait traiter.
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx({
        "id": "uuid-manuel", "date": "2026-07-10", "date_valeur": "2026-07-10",
        "libelle": "Café", "libelle_op": "Café", "reference": "",
        "type": "", "categorie": "Alimentation", "sous_cat": "",
        "info": "", "montant": -4.50, "pointee": 0,
    })
    p = _write(tmp_path, "r.csv",
               "Date;Libelle;Reference;Montant\n"
               "10/07/2026;BOULANGERIE DUPONT;REF001;-4,50\n"
               "10/07/2026;PARKING CENTRE;REF002;-4,50\n")
    assert import_csv(p, db) == (2, 0, 0, 0, 0, 0)
    libelles = sorted(dict(r)["libelle"] for r in db.list_tx())
    assert libelles == ["BOULANGERIE DUPONT", "Café", "PARKING CENTRE"]


def test_import_csv_dedup_reference_changee_entre_exports(tmp_path):
    # Certaines banques changent la référence d'un export à l'autre : le
    # libellé nettoyé doit suffire à reconnaître le doublon.
    db = Database(str(tmp_path / "t.db"))
    a = _write(tmp_path, "a.csv",
               "Date;Libelle;Reference;Montant\n"
               "08/06/2026;ALPHATEL;REF-EXPORT-1;-43,00\n")
    b = _write(tmp_path, "b.csv",
               "Date;Libelle;Reference;Montant\n"
               "08/06/2026;ALPHATEL;REF-EXPORT-2;-43,00\n")
    assert import_csv(a, db) == (1, 0, 0, 0, 0, 0)
    assert import_csv(b, db) == (0, 1, 0, 0, 0, 0)
    assert len(list(db.list_tx())) == 1


def test_import_csv_categories_banque_ramenees_au_canon(tmp_path):
    # Les catégories des exports BPCE ne doivent plus créer de catégories
    # parasites : « A categoriser… » → Non classé, « Revenus et rentrees
    # d'argent » → Revenus.
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "c.csv",
               "Date;Libelle;Categorie;Montant\n"
               "01/06/2026;VIR RECU X;Revenus et rentrees d'argent;100,00\n"
               "02/06/2026;PRLV Y;A categoriser - sortie d'argent;-10,00\n")
    assert import_csv(p, db) == (2, 0, 0, 0, 0, 0)
    cats = {dict(r)["categorie"] for r in db.list_tx()}
    assert cats == {"Revenus", "Non classé"}


def test_import_csv_utf8_accents(tmp_path):
    # Régression : un fichier UTF-8 était lu en Windows-1252 → « CRÃ‰DIT ».
    p = tmp_path / "utf8.csv"
    p.write_bytes("Date;Libelle;Montant\n23/06/2026;CRÉDIT CAFÉ;-2,50\n".encode("utf-8"))
    db = Database(str(tmp_path / "t.db"))
    assert import_csv(str(p), db) == (1, 0, 0, 0, 0, 0)
    rows = [dict(r) for r in db.list_tx()]
    assert rows[0]["libelle"] == "CRÉDIT CAFÉ"


def test_import_csv_cp1252_accents(tmp_path):
    # L'encodage habituel des banques françaises doit continuer de fonctionner.
    p = tmp_path / "cp1252.csv"
    p.write_bytes("Date;Libelle;Montant\n23/06/2026;CRÉDIT CAFÉ;-2,50\n".encode("cp1252"))
    db = Database(str(tmp_path / "t.db"))
    assert import_csv(str(p), db) == (1, 0, 0, 0, 0, 0)
    rows = [dict(r) for r in db.list_tx()]
    assert rows[0]["libelle"] == "CRÉDIT CAFÉ"


def test_import_csv_pointage_automatique(tmp_path):
    # La colonne « Pointage operation » de la banque (« x » = passée en
    # banque) pointe automatiquement les nouvelles opérations.
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "p.csv",
               "Date;Libelle;Montant;Pointage operation\n"
               "01/06/2026;ALPHATEL;-43,00;x\n"
               "09/06/2026;PISCINE;-24,80;0\n")
    assert import_csv(p, db) == (2, 0, 0, 0, 0, 0)
    par_lib = {dict(r)["libelle"]: dict(r)["pointee"] for r in db.list_tx()}
    assert par_lib == {"ALPHATEL": 1, "PISCINE": 0}


def test_import_csv_pointage_confirme_les_existantes(tmp_path):
    # Une opération déjà en base (non pointée) que la banque marque « x »
    # est pointée automatiquement lors de l'import (jamais dépointée).
    db = Database(str(tmp_path / "t.db"))
    db.insert_tx({
        "id": "uuid-1", "date": "2026-06-01", "date_valeur": "2026-06-01",
        "libelle": "Alphatel", "libelle_op": "Alphatel", "reference": "",
        "type": "", "categorie": "Logement - maison", "sous_cat": "", "info": "",
        "montant": -43.00, "pointee": 0,
    })
    db.insert_tx({
        "id": "uuid-2", "date": "2026-06-02", "date_valeur": "2026-06-02",
        "libelle": "SERVICE DES EAUX", "libelle_op": "SERVICE DES EAUX", "reference": "",
        "type": "", "categorie": "Logement - maison", "sous_cat": "", "info": "",
        "montant": -22.50, "pointee": 1,
    })
    p = _write(tmp_path, "p.csv",
               "Date;Libelle;Montant;Pointage operation\n"
               "01/06/2026;ALPHATEL;-43,00;x\n"
               "02/06/2026;SERVICE DES EAUX;-22,50;0\n")
    # 0 importée, 2 doublons, 1 pointée automatiquement (Alphatel)
    assert import_csv(p, db) == (0, 2, 0, 1, 0, 0)
    etats = {dict(r)["libelle"]: dict(r)["pointee"] for r in db.list_tx()}
    assert etats["Alphatel"] == 1     # confirmée par le relevé
    assert etats["SERVICE DES EAUX"] == 1       # « 0 » banque ne dépointe JAMAIS


def test_import_csv_montant_illisible_signale(tmp_path):
    # Un montant illisible ne doit PAS entrer en base à 0 € : la ligne est
    # écartée et comptée dans le 3e élément du résultat.
    db = Database(str(tmp_path / "t.db"))
    csv_path = _write(tmp_path, "bad.csv",
                      "Date;Libelle;Montant\n05/01/2026;Loyer;-800,00\n06/01/2026;Bizarre;douze euros\n")
    assert import_csv(csv_path, db) == (1, 0, 1, 0, 0, 0)
    assert len(list(db.list_tx())) == 1


def test_import_csv_ecarte_le_recapitulatif_de_debit_differe(tmp_path):
    # Le relevé du compte contient, le jour du prélèvement, une ligne qui
    # totalise les achats carte du mois. Elle ne doit JAMAIS être importée :
    # les achats sont déjà détaillés (demande du 05/08/2026).
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "releve.csv",
               "Date;Libelle;Type operation;Categorie;Montant;Pointage operation\n"
               "05/08/2026;DELTAMOBILE;Prelevement;Logement;-78,50;x\n"
               "04/08/2026;DEBIT DIFFERE N° ...1234;Carte bancaire;"
               "Transaction exclue;-1016,31;x\n")
    # 1 importée, 0 doublon, 0 illisible, 0 pointée, 1 récapitulatif écarté
    assert import_csv(p, db) == (1, 0, 0, 0, 1, 0)
    libelles = [dict(r)["libelle"] for r in db.list_tx()]
    assert libelles == ["DELTAMOBILE"]


def test_import_csv_recapitulatif_reconnu_quelle_que_soit_l_ecriture(tmp_path):
    # Même écarté quand la banque écrit le libellé autrement (accents,
    # minuscules, « CUMUL DES DEBITS DIFFERES »).
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "releve.csv",
               "Date;Libelle;Montant\n"
               "04/07/2026;Débit différé carte 1234;-100,00\n"
               "04/06/2026;CUMUL DES DEBITS DIFFERES;-200,00\n")
    assert import_csv(p, db) == (0, 0, 0, 0, 2, 0)
    assert len(list(db.list_tx())) == 0


# ── Échéances saisies d'avance rattachées au relevé ──────────────────────────

def _echeance(db, **kw):
    """Insère une échéance prévue (comme « Générer les échéances du mois »)."""
    tx = {"id": "prev-1", "date": "2026-08-10", "date_valeur": "2026-08-10",
          "libelle": "PRETIS", "libelle_op": "PRETIS", "reference": "",
          "type": "Prelevement", "categorie": "Crédits & emprunts",
          "sous_cat": "", "info": "", "montant": -600.00,
          "pointee": 0, "prevue": 1}
    tx.update(kw)
    db.insert_tx(tx)
    return tx


def _releve(tmp_path, lignes: str, nom="releve.csv"):
    p = tmp_path / nom
    p.write_text("Date;Libelle;Montant;Pointage operation\n" + lignes,
                 encoding="utf-8")
    return str(p)


def test_echeance_prevue_rattachee_malgre_le_decalage_de_date(tmp_path):
    """Le cas qui créait un doublon : l'échéance était prévue le 10, la banque
    l'a passée le 12 sous un libellé à elle."""
    db = Database(str(tmp_path / "t.db"))
    _echeance(db)
    p = _releve(tmp_path, "12/08/2026;PRLV SEPA PRETIS 1234567;-600,00;x\n")

    res = import_csv(p, db)
    assert (res.importees, res.rapprochees) == (0, 1)

    txs = [dict(t) for t in db.list_tx()]
    assert len(txs) == 1                    # une seule ligne, pas deux
    t = txs[0]
    assert t["date"] == "2026-08-12"        # date réelle de la banque
    assert t["pointee"] == 1 and t["prevue"] == 0
    assert t["libelle"] == "PRETIS"        # libellé lisible conservé
    assert t["libelle_op"] == "PRLV SEPA PRETIS 1234567"
    assert t["categorie"] == "Crédits & emprunts"   # catégorie du prévisionnel


def test_echeance_prevue_montant_variable(tmp_path):
    """Facture d'électricité : le montant diffère, mais le libellé concorde."""
    db = Database(str(tmp_path / "t.db"))
    _echeance(db, libelle="ENERGIA VERTE", montant=-110.00,
              categorie="Logement", date="2026-08-15", date_valeur="2026-08-15")
    p = _releve(tmp_path, "17/08/2026;ENERGIA VERTE SAS;-125,00;x\n")

    res = import_csv(p, db)
    assert (res.importees, res.rapprochees) == (0, 1)
    t = [dict(x) for x in db.list_tx()][0]
    assert t["montant"] == -125.00          # le montant du relevé l'emporte
    assert t["categorie"] == "Logement"


def test_echeance_prevue_date_exacte_reste_un_doublon_pointe(tmp_path):
    """Quand tout tombe juste, l'ancien filet suffit : la ligne est pointée
    et cesse d'être une prévision."""
    db = Database(str(tmp_path / "t.db"))
    _echeance(db)
    p = _releve(tmp_path, "10/08/2026;PRETIS;-600,00;x\n")

    res = import_csv(p, db)
    assert (res.importees, res.doublons, res.pointees) == (0, 1, 1)
    t = [dict(x) for x in db.list_tx()][0]
    assert t["pointee"] == 1 and t["prevue"] == 0


def test_echeance_prevue_trop_loin_dans_le_temps(tmp_path):
    """Au-delà de la tolérance, aucun rapprochement : la ligne est importée
    normalement (un doublon visible vaut mieux qu'une confusion)."""
    db = Database(str(tmp_path / "t.db"))
    _echeance(db)
    p = _releve(tmp_path, "25/08/2026;PRLV SEPA PRETIS;-600,00;x\n")

    res = import_csv(p, db)
    assert (res.importees, res.rapprochees) == (1, 0)
    assert len(db.list_tx()) == 2


def test_echeance_prevue_ne_capte_pas_une_depense_sans_rapport(tmp_path):
    """Montant et libellé différents : la dépense réelle doit être importée,
    l'échéance rester en attente."""
    db = Database(str(tmp_path / "t.db"))
    _echeance(db)
    p = _releve(tmp_path, "11/08/2026;E-MARCHE;-67,00;x\n")

    res = import_csv(p, db)
    assert (res.importees, res.rapprochees) == (1, 0)
    prevues = [dict(t) for t in db.list_tx() if t["prevue"]]
    assert len(prevues) == 1 and prevues[0]["pointee"] == 0


def test_echeance_prevue_une_seule_ligne_par_echeance(tmp_path):
    """Deux prélèvements du même montant dans la fenêtre ne doivent pas se
    rattacher à la même échéance."""
    db = Database(str(tmp_path / "t.db"))
    _echeance(db)
    _echeance(db, id="prev-2", date="2026-08-11", date_valeur="2026-08-11",
              libelle="PRETIS BIS")
    p = _releve(tmp_path,
                "12/08/2026;PRLV PRETIS;-600,00;x\n"
                "13/08/2026;PRLV PRETIS;-600,00;x\n")

    res = import_csv(p, db)
    assert (res.importees, res.rapprochees) == (0, 2)
    assert len(db.list_tx()) == 2
    assert all(dict(t)["prevue"] == 0 for t in db.list_tx())


def test_echeance_prevue_non_pointee_si_le_releve_ne_confirme_pas(tmp_path):
    """Ligne du relevé encore « en attente » (pas de « x ») : l'échéance est
    complétée mais reste non pointée."""
    db = Database(str(tmp_path / "t.db"))
    _echeance(db)
    p = _releve(tmp_path, "12/08/2026;PRLV SEPA PRETIS;-600,00;\n")

    res = import_csv(p, db)
    assert res.rapprochees == 1
    t = [dict(x) for x in db.list_tx()][0]
    assert t["pointee"] == 0 and t["prevue"] == 0 and t["date"] == "2026-08-12"


def test_echeances_de_meme_libelle_gardees_pour_leur_montant_exact(tmp_path):
    """Deux rentrées prévues du même émetteur, et une troisième inattendue, en
    tête du relevé : au libellé, elle prenait la première prévue, la suivante
    prenait l'autre, et les catégories se retrouvaient croisées sans un mot."""
    db = Database(str(tmp_path / "t.db"))
    _echeance(db, id="prev-300", libelle="ACME CONSEIL", montant=300.00,
              categorie="Remboursements", type="Virement recu")
    _echeance(db, id="prev-500", libelle="ACME CONSEIL", montant=500.00,
              categorie="Salaire", type="Virement recu")
    p = _releve(tmp_path,
                "12/08/2026;ACME CONSEIL;50,00;x\n"
                "12/08/2026;ACME CONSEIL;300,00;x\n"
                "12/08/2026;ACME CONSEIL;500,00;x\n")

    res = import_csv(p, db)
    assert (res.importees, res.rapprochees) == (1, 2)
    par_montant = {dict(t)["montant"]: dict(t) for t in db.list_tx()}
    assert par_montant[300.00]["id"] == "prev-300"
    assert par_montant[300.00]["categorie"] == "Remboursements"
    assert par_montant[500.00]["id"] == "prev-500"
    assert par_montant[500.00]["categorie"] == "Salaire"
    assert par_montant[50.00]["id"] not in ("prev-300", "prev-500")


def test_echeance_sans_ligne_exacte_reste_ouverte_au_libelle(tmp_path):
    """La réserve ne vaut que pour une prévue dont le montant exact figure au
    relevé : l'autre, à montant variable, se rattache toujours au libellé."""
    db = Database(str(tmp_path / "t.db"))
    _echeance(db, id="prev-300", libelle="ACME CONSEIL", montant=300.00,
              categorie="Remboursements", type="Virement recu")
    _echeance(db, id="prev-500", libelle="ACME CONSEIL", montant=500.00,
              categorie="Salaire", type="Virement recu")
    p = _releve(tmp_path,
                "12/08/2026;ACME CONSEIL;520,00;x\n"
                "12/08/2026;ACME CONSEIL;300,00;x\n")

    res = import_csv(p, db)
    assert (res.importees, res.rapprochees) == (0, 2)
    par_montant = {dict(t)["montant"]: dict(t) for t in db.list_tx()}
    assert par_montant[300.00]["id"] == "prev-300"
    assert par_montant[520.00]["id"] == "prev-500"


def test_import_csv_sans_colonne_pointage_tout_est_pointe(tmp_path):
    """Relevé d'une banque qui ne fournit pas de colonne « Pointage » :
    un relevé ne porte que des opérations déjà passées en banque, elles
    sont donc toutes pointées — sans quoi le solde du Bilan resterait
    figé sur le solde de départ après l'import (cf. l'OFX, qui pointe
    tout de la même façon)."""
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "ca.csv",
               "Date;Libelle;Debit euros;Credit euros\n"
               "01/09/2026;VIREMENT SALAIRE;;2450,00\n"
               "02/09/2026;PRLV EDF;89,40;\n")
    assert import_csv(p, db) == (2, 0, 0, 0, 0, 0)
    assert all(dict(r)["pointee"] == 1 for r in db.list_tx())


def test_import_csv_colonne_pointage_reste_prioritaire(tmp_path):
    """La règle ci-dessus ne s'applique QUE faute de colonne : quand le
    relevé en a une (BPCE), une ligne encore en attente reste non pointée."""
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "bpce.csv",
               "Date;Libelle;Montant;Pointage operation\n"
               "01/09/2026;PASSEE;-10,00;x\n"
               "02/09/2026;EN ATTENTE;-20,00;\n")
    assert import_csv(p, db) == (2, 0, 0, 0, 0, 0)
    etats = {dict(r)["libelle"]: dict(r)["pointee"] for r in db.list_tx()}
    assert etats == {"PASSEE": 1, "EN ATTENTE": 0}


def test_import_csv_classe_d_apres_le_libelle(tmp_path):
    """Dernier recours de la catégorisation : les motifs intégrés
    (« carrefour » → Alimentation). Sans eux, un nouvel utilisateur — qui
    n'a encore écrit aucune règle et n'a aucun historique — voyait tout son
    relevé arriver en « Non classé »."""
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "r.csv",
               "Date;Libelle;Montant\n"
               "01/09/2026;VIREMENT SALAIRE SEPTEMBRE;2450,00\n"
               "02/09/2026;PRLV EDF FACTURE;-89,40\n"
               "03/09/2026;PAIEMENT PAR CARTE CARREFOUR MARKET;-52,30\n"
               "04/09/2026;RETRAIT DAB 04/09;-50,00\n")
    import_csv(p, db)
    cats = {dict(r)["libelle"]: dict(r)["categorie"] for r in db.list_tx()}
    assert cats["VIREMENT SALAIRE SEPTEMBRE"] == "Revenus"
    assert cats["PRLV EDF FACTURE"] == "Logement - maison"
    assert cats["PAIEMENT PAR CARTE CARREFOUR MARKET"] == "Alimentation"
    # Aucun motif ne correspond : la ligne reste à classer par l'utilisateur.
    assert cats["RETRAIT DAB 04/09"] == "Non classé"


def test_import_csv_la_regle_de_l_utilisateur_prime_sur_le_motif(tmp_path):
    """Une règle écrite à la main l'emporte sur les motifs intégrés."""
    db = Database(str(tmp_path / "t.db"))
    db.insert_rule({"id": "r1", "pattern": "CARREFOUR", "amount": None,
                    "categorie": "Loisirs", "sous_cat": "",
                    "no_overwrite": 0, "created_at": "2026-01-01"})
    p = _write(tmp_path, "r.csv",
               "Date;Libelle;Montant\n03/09/2026;CARREFOUR MARKET;-52,30\n")
    import_csv(p, db)
    assert [dict(r)["categorie"] for r in db.list_tx()] == ["Loisirs"]


def test_import_csv_la_categorie_de_la_banque_prime_sur_le_motif(tmp_path):
    """Quand le relevé porte lui-même une catégorie, elle est respectée."""
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "r.csv",
               "Date;Libelle;Categorie;Montant\n"
               "03/09/2026;CARREFOUR MARKET;Shopping;-52,30\n")
    import_csv(p, db)
    assert [dict(r)["categorie"] for r in db.list_tx()] == ["Shopping"]


# ── Diagnostic : pourquoi ce relevé n'a rien donné ? ─────────────────────────

def test_diagnostic_separateur_virgule():
    """Le cas Revolut / N26 : colonnes séparées par des virgules."""
    txt = ("Type,Description,Started Date,Amount\n"
           "CARD_PAYMENT,Carrefour,2026-09-05,-52.30\n")
    msg = diagnostiquer_releve(txt)
    assert msg and "virgule" in msg.lower()


def test_diagnostic_colonnes_mal_nommees():
    """Le cas Boursorama : une colonne « label » au lieu de « libellé »."""
    txt = ("dateOp;dateVal;label;amount\n"
           "05/09/2026;05/09/2026;CARREFOUR;-52,30\n")
    msg = diagnostiquer_releve(txt)
    assert msg and "Date;Libelle;Montant" in msg


def test_diagnostic_dates_au_mauvais_format():
    """En-tête reconnue, mais dates en 2026-09-05 : rien n'est importé."""
    txt = "Date;Libelle;Montant\n2026-09-05;CARREFOUR;-52,30\n"
    msg = diagnostiquer_releve(txt)
    assert msg and "05/01/2026" in msg and "« année d'abord »" in msg


def test_diagnostic_releve_correct_ne_dit_rien():
    txt = "Date;Libelle;Montant\n05/09/2026;CARREFOUR;-52,30\n"
    assert diagnostiquer_releve(txt) is None


def test_entete_introuvable_explique_quoi_faire(tmp_path):
    """Le message d'erreur dit à l'utilisateur ce qu'il doit corriger."""
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "boursorama.csv",
               "dateOp;dateVal;label;amount\n05/09/2026;CARREFOUR;x;-52,30\n")
    with pytest.raises(ValueError) as err:
        import_csv(p, db)
    assert "Date;Libelle;Montant" in str(err.value)


def test_colonne_montant_introuvable_refuse_l_import(tmp_path):
    """En-tête reconnue (date, libellé) mais aucune colonne de montant : tout
    entrait à 0,00 €, sans un mot (audit du 23/09/2026). L'import est refusé,
    rien n'est enregistré, et le message cite les colonnes trouvées."""
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "somme.csv",
               "Date;Libellé;Somme\n05/09/2026;LOYER;-650,00\n"
               "06/09/2026;SALAIRE;2100,00\n")
    with pytest.raises(ValueError) as err:
        import_csv(p, db)
    assert "Montant" in str(err.value)
    assert "Somme" in str(err.value)
    assert db.list_tx() == []


def test_colonne_debit_seule_suffit(tmp_path):
    """Une colonne « Débit » sans « Crédit » reste un relevé valable."""
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "debit.csv",
               "Date;Libelle;Debit\n05/09/2026;LOYER;650,00\n")
    import_csv(p, db)
    assert [t["montant"] for t in db.list_tx()] == [-650.0]


# ── Relevé Crédit Agricole : libellés multilignes et bloc « débit différé » ──
#
# L'export CSV du Crédit Agricole a deux particularités que les autres banques
# n'ont pas (constatées sur un vrai relevé le 16/09/2026) :
#   - le libellé tient sur PLUSIEURS LIGNES entre guillemets (nature de
#     l'opération, tiers, puis références SEPA) ;
#   - le fichier se termine par le DÉTAIL des achats carte du mois, alors que
#     le compte porte déjà la ligne « DEPENSES CARTE » qui les totalise.

_CA_CARTE = (
    'Date;Libelle;Debit euros;Credit euros;\n'
    '31/08/2026;"Prelevement carte\n'
    'DEPENSES CARTE X1234 AU 20/08/26\n'
    '\n'
    '";912,40;;\n'
    '25/08/2026;"Prelevement\n'
    'SFR - SFR - SFR Prlvt SEPA 12-345AB-01 000111222333\n'
    '\n'
    '++GP20260101000000001\n'
    'FR00ZZZ123456\n'
    '000111222333 12-345AB-01";24,99;;\n'
)


def test_import_ca_ecarte_le_prelevement_carte_global(tmp_path):
    # « DEPENSES CARTE X1234 AU 20/08/26 » totalise les achats détaillés plus
    # bas dans le même fichier : l'importer les compterait deux fois.
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "ca.csv", _CA_CARTE)
    # 1 importée (SFR), 1 récapitulatif écarté
    assert import_csv(p, db) == (1, 0, 0, 0, 1, 0)


def test_import_ca_libelle_multiligne_reste_lisible(tmp_path):
    # Les morceaux du libellé doivent être séparés par des espaces, et les
    # références SEPA rangées dans « info » plutôt que collées au libellé.
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "ca.csv", _CA_CARTE)
    import_csv(p, db)
    tx = [dict(r) for r in db.list_tx()][0]
    assert tx["libelle"] == (
        "Prelevement SFR - SFR - SFR Prlvt SEPA 12-345AB-01 000111222333")
    assert "FR00ZZZ123456" in tx["info"]
    assert "\n" not in tx["libelle"]


def test_import_ca_garde_la_cotisation_de_carte(tmp_path):
    # Faux positif : le libellé de la cotisation annuelle contient « à débit
    # différé » — c'est un vrai frais bancaire, pas un récapitulatif.
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "cotis.csv",
               'Date;Libelle;Debit euros;Credit euros;\n'
               '13/05/2026;"Prelevement\n'
               "Cotisation carte 497000XXXXX1234 - Fourniture d'une carte de debit\n"
               'International a debit differe\n'
               '";50,00;;\n')
    assert import_csv(p, db) == (1, 0, 0, 0, 0, 0)
    assert [dict(r)["montant"] for r in db.list_tx()] == [-50.00]


@pytest.mark.parametrize("libelle", [
    "FRAIS CARTE DEBIT DIFFERE",
    "Commission sur débit différé",
    "INTERETS DE RETARD DEBIT DIFFERE",
    "FRAIS DEPENSES CARTE HORS ZONE EURO",
])
def test_import_garde_un_frais_qui_parle_de_debit_differe(tmp_path, libelle):
    # Défaut relevé le 25-11-2026 : toute ligne contenant « débit différé »
    # était écartée comme récapitulatif. Un vrai frais de la banque qui cite
    # le débit différé disparaissait donc du relevé sans un mot.
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "frais.csv",
               "Date;Libelle;Montant\n"
               f"10/03/2026;{libelle};-10,00\n"
               "04/03/2026;DEBIT DIFFERE N° ...1234;-500,00\n")
    # Le frais est importé, le récapitulatif reste écarté.
    assert import_csv(p, db) == (1, 0, 0, 0, 1, 0)
    assert [dict(r)["montant"] for r in db.list_tx()] == [-10.00]


# ── Le même relevé dans deux comptes différents (bug du 16/09/2026) ──
#
# L'identifiant d'une opération importée se fabriquait à partir de sa date,
# de son montant et de sa référence bancaire — SANS le compte. Deux comptes
# de la même banque, ou un relevé importé par erreur dans le mauvais compte
# puis dans le bon, produisaient donc deux fois le même identifiant : l'import
# échouait en bloc sur « UNIQUE constraint failed: transactions.id », sans rien
# importer et sans message compréhensible.

def test_meme_releve_dans_deux_comptes(tmp_path):
    """Le même relevé doit pouvoir être importé dans deux comptes distincts."""
    db = Database(str(tmp_path / "t.db"))
    csv_path = _write_csv(tmp_path)

    premier = db.compte_id
    assert import_csv(csv_path, db)[:3] == (2, 0, 0)

    second = db.add_compte("Deuxième compte", solde_initial=0.0)
    db.set_compte_courant(second)
    assert import_csv(csv_path, db)[:3] == (2, 0, 0)

    # Chaque compte a ses deux opérations, et aucune n'a changé de camp.
    assert db.nb_operations(premier) == 2
    assert db.nb_operations(second) == 2


def test_releve_importe_dans_le_mauvais_compte_puis_dans_le_bon(tmp_path):
    """Cas vécu : le relevé part dans le mauvais compte, on l'y laisse, et
    l'import dans le bon compte doit malgré tout aboutir."""
    db = Database(str(tmp_path / "t.db"))
    csv_path = _write_csv(tmp_path)

    mauvais = db.compte_id
    import_csv(csv_path, db)

    bon = db.add_compte("Le bon compte", solde_initial=0.0)
    db.set_compte_courant(bon)
    importees, doublons, mauvaises = import_csv(csv_path, db)[:3]
    assert (importees, doublons, mauvaises) == (2, 0, 0)
    assert db.nb_operations(mauvais) == 2
    assert db.nb_operations(bon) == 2


# ── Relevé Crédit Agricole : le détail des achats carte (16/09/2026) ──
#
# Le bas du fichier détaille les achats carte, lot par lot, sous « Encours
# débité le … ». Ces lignes n'ont pas de colonne Type : importées telles
# quelles, elles n'étaient pas reconnues comme des paiements par carte, et
# leur date de valeur restait celle de l'achat. Le bandeau « Encours carte »
# du Bilan, qui repère le débit différé à cet écart de dates, restait caché.
# Le haut du fichier annonce en plus le montant du lot suivant, dont le
# détail n'est pas fourni (« Encours sur 1 carte(s) débité(s) en septembre »).

_CA_COMPLET = (
    'Telechargement du 15/09/2026;\n'
    '\n'
    'Solde au 15/09/2026 1 523,40 €\n'
    '\n'
    ';Encours sur 1 carte(s) débité(s) en septembre; 764,10 €\n'
    '\n'
    'Date;Libellé;Débit euros;Crédit euros;\n'
    + _CA_CARTE.split('\n', 1)[1]
    + '\n'
    'M.       DUPONT JEAN - Titulaire;\n'
    '\n'
    'Encours débité le 31 août 2026;-912.40 €\n'
    '\n'
    'Date;Libellé;Débit euros;Crédit euros;\n'
    '20/07/2026;MP*CARREFOUR CENTRE VILLE ;87,50;;\n'
    '15/08/2026;LIBRAIRIE DE LA GARE ;6,20;;\n'
)


def test_import_ca_detail_carte_reconnu_et_date_du_debit(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "ca.csv", _CA_COMPLET)
    import_csv(p, db)
    txs = {dict(r)["libelle"]: dict(r) for r in db.list_tx()}
    achat = txs["MP*CARREFOUR CENTRE VILLE"]
    assert achat["date"] == "2026-07-20"
    assert achat["type"] == "Carte bancaire"
    assert achat["date_valeur"] == "2026-08-31"   # le jour du prélèvement
    # Les opérations du haut du fichier ne changent pas
    sfr = [t for t in txs.values() if "SFR" in t["libelle"]][0]
    assert sfr["type"] == ""
    assert sfr["date_valeur"] == sfr["date"]


def test_import_ca_reimport_repare_les_achats_deja_importes(tmp_path):
    # Une base importée avant la correction : les achats sont là, sans type
    # ni date de débit. Réimporter le même fichier doit les réparer, sans
    # rien ajouter.
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "ca.csv", _CA_COMPLET)
    import_csv(p, db)
    for r in db.list_tx():
        db.update_tx(r["id"], {"type": "", "date_valeur": r["date"]})

    importees = import_csv(p, db)[0]
    assert importees == 0
    achat = [dict(r) for r in db.list_tx()
             if dict(r)["libelle"].startswith("MP*CARREFOUR")][0]
    assert achat["type"] == "Carte bancaire"
    assert achat["date_valeur"] == "2026-08-31"


def test_import_ca_retient_l_encours_annonce(tmp_path):
    from comptesbudget.csv_import import encours_carte_annonce
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "ca.csv", _CA_COMPLET)
    import_csv(p, db)
    annonce = encours_carte_annonce(db)
    assert annonce["montant"] == -764.10
    # Septembre 2026 : le 30 est un mercredi, dernier jour ouvré du mois
    assert annonce["debit"] == "2026-09-30"
    assert annonce["releve"] == "2026-09-15"
    # Propre au compte : un autre compte n'en hérite pas
    autre = db.add_compte("Autre", solde_initial=0.0)
    db.set_compte_courant(autre)
    assert encours_carte_annonce(db) is None


def test_releve_ordinaire_n_annonce_aucun_encours(tmp_path):
    from comptesbudget.csv_import import encours_carte_annonce
    db = Database(str(tmp_path / "t.db"))
    import_csv(_write_csv(tmp_path), db)
    assert encours_carte_annonce(db) is None


# ── Dates sans zéro (lot « autres utilisateurs », 26/09/2026) ──
#
# Un relevé réenregistré dans un tableur perd souvent les zéros de tête :
# « 5/9/2026 ». Ces lignes étaient écartées sans le moindre message.

def test_parse_french_date_sans_zero_et_annee_courte():
    assert parse_french_date("5/9/2026") == "2026-09-05"
    assert parse_french_date("05/09/26") == "2026-09-05"
    assert parse_french_date("31/02/2026") is None     # date impossible


def test_import_csv_dates_sans_zero(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "r.csv",
               "Date;Libelle;Montant\n"
               "5/9/2026;BOULANGERIE;-4,50\n"
               "15/9/2026;LIBRAIRIE;-12,00\n")
    assert import_csv(p, db).importees == 2


def test_import_csv_date_illisible_signalee(tmp_path):
    # Une ligne qui porte un montant mais dont la date ne se lit pas est une
    # opération perdue : elle doit être comptée, pas oubliée.
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "r.csv",
               "Date;Libelle;Montant\n"
               "05/09/2026;BOULANGERIE;-4,50\n"
               "le 6 sept;LIBRAIRIE;-12,00\n")
    res = import_csv(p, db)
    assert (res.importees, res.illisibles) == (1, 1)


# ── Ligne récapitulative (lot « autres utilisateurs », 26/09/2026) ──
#
# Envisagé puis écarté : garder le récapitulatif quand le fichier ne
# détaille pas les achats. Certaines banques donnent ces achats dans un
# relevé de CARTE séparé : importé après le relevé du compte, il les
# aurait fait compter deux fois. Le récapitulatif reste donc écarté, et
# le message d'import invite à importer aussi le relevé de la carte.

def test_recapitulatif_ecarte_si_les_achats_sont_detailles(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "r.csv",
               "Date;Libelle;Montant\n"
               "02/09/2026;CB LIBRAIRIE 28/08;-20,00\n"
               "05/09/2026;DEBIT DIFFERE CARTE X1234;-20,00\n"
               "06/09/2026;PRLV SEPA EDF;-50,00\n")
    res = import_csv(p, db)
    assert (res.importees, res.recaps) == (2, 1)


def test_ligne_datee_sans_montant_n_est_pas_une_operation(tmp_path):
    """« 30/06/2024;SOLDE AU 30/06/2024; » devenait une operation de 0,00 €,
    pointee et comptee parmi les importees (audit du 08/10/2026). Elle est
    maintenant ecartee et comptee, comme une ligne illisible ; un « 0,00 »
    ecrit, lui, reste lu."""
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "solde.csv",
               "Date;Libelle;Montant\n"
               "30/06/2024;SOLDE AU 30/06/2024;\n"
               "01/07/2024;LOYER;-650,00\n")
    res = import_csv(p, db)
    assert res.importees == 1
    assert res.illisibles == 1
    libelles = [t["libelle"] for t in db.list_tx()]
    assert not any("SOLDE" in lib for lib in libelles)


def test_debit_et_credit_vides_ne_font_pas_une_operation(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    p = _write(tmp_path, "dc.csv",
               "Date;Libelle;Debit;Credit\n"
               "30/06/2024;SOLDE AU 30/06/2024;;\n"
               "01/07/2024;LOYER;650,00;\n")
    res = import_csv(p, db)
    assert res.importees == 1 and res.illisibles == 1
