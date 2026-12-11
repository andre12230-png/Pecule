"""« Rapprocher des factures » : le nom du magasin lu dans le nom du fichier.

Décision de l'auteur du 08-12-2026 (option A) : quand le nom du fichier donne
un magasin (« Leclerc_2026-11-03_45,20EUR.pdf »), seules les opérations dont
le libellé contient ce nom sont proposées. Avant, seuls la date et le montant
comptaient : des tickets Leclerc se voyaient proposer un prélèvement Verisure
ou SFR du même montant."""
from comptesbudget import pieces


def _op(id_, date, montant, libelle, libelle_op=None):
    return {"id": id_, "date": date, "montant": montant, "libelle": libelle,
            "libelle_op": libelle if libelle_op is None else libelle_op}


def _pdf(dossier, nom, contenu=b"%PDF-1.4"):
    f = dossier / nom
    f.write_bytes(contenu + nom.encode())       # contenus tous différents
    return f


def _rapprocher(dossier, ops):
    """{nom du fichier: [[ids des opérations d'une proposition], …]}."""
    res = pieces.rapprocher_dossier(dossier, ops, deja=set())
    return {r["fichier"].name: [[o["id"] for o in p["operations"]]
                                for p in r["propositions"]] for r in res}


# ── Lecture du nom du magasin ────────────────────────────────────

def test_lire_le_magasin_dans_le_nom_du_fichier():
    assert pieces.lire_magasin("Leclerc_2026-11-03_45,20EUR.pdf") == ["leclerc"]
    assert pieces.lire_magasin("Lidl_2026-12-01_10h30_12,00EUR.pdf") == ["lidl"]
    assert pieces.lire_magasin("E-Leclerc_2026-11-03_45,20EUR.pdf") == ["leclerc"]
    assert pieces.lire_magasin(
        "Intermarché Super_2026-11-03_9,90EUR.pdf") == ["intermarche", "super"]


def test_pas_de_magasin_sans_nom_avant_la_date_ou_avec_un_mot_generique():
    for nom in ("2026-03-01_120,00EUR.pdf",
                "Facture_2026-03-01_120,00EUR.pdf",
                "ticket de caisse_2026-03-01_120,00EUR.pdf",
                "Reçu n° 12_2026-03-01_120,00EUR.pdf",
                "Q8_2026-03-01_50,00EUR.pdf",          # mots trop courts
                "scan.pdf"):                           # nom illisible
        assert pieces.lire_magasin(nom) is None, nom


# ── Le filtre dans le rapprochement ──────────────────────────────

def test_un_ticket_leclerc_ne_va_pas_sur_un_autre_prelevement(tmp_path):
    ops = [_op("verisure", "2026-11-05", -45.20, "VERISURE"),
           _op("sfr", "2026-11-04", -45.20, "SFR")]
    _pdf(tmp_path, "Leclerc_2026-11-03_45,20EUR.pdf")
    assert _rapprocher(tmp_path, ops) == {"Leclerc_2026-11-03_45,20EUR.pdf": []}


def test_un_ticket_leclerc_va_sur_l_operation_leclerc(tmp_path):
    ops = [_op("verisure", "2026-11-03", -45.20, "VERISURE"),
           _op("leclerc", "2026-11-05", -45.20, "E-LECLERC")]
    _pdf(tmp_path, "Leclerc_2026-11-03_45,20EUR.pdf")
    assert _rapprocher(tmp_path, ops)["Leclerc_2026-11-03_45,20EUR.pdf"] == \
        [["leclerc"]]


def test_le_libelle_de_la_banque_suffit_si_l_affiche_a_ete_renomme(tmp_path):
    ops = [_op("a", "2026-11-05", -45.20, "Courses",
               libelle_op="CB E.LECLERC 03/11")]
    _pdf(tmp_path, "Leclerc_2026-11-03_45,20EUR.pdf")
    assert _rapprocher(tmp_path, ops)["Leclerc_2026-11-03_45,20EUR.pdf"] == \
        [["a"]]


def test_accents_et_majuscules_ne_comptent_pas(tmp_path):
    ops = [_op("a", "2026-11-05", -9.90, "CB INTERMARCHE SUPER")]
    _pdf(tmp_path, "Intermarché Super_2026-11-03_9,90EUR.pdf")
    assert _rapprocher(tmp_path, ops)[
        "Intermarché Super_2026-11-03_9,90EUR.pdf"] == [["a"]]


def test_amazon_reconnu_sous_l_abreviation_amzn(tmp_path):
    ops = [_op("a", "2026-06-05", -30.00, "AMZN MKTP FR")]
    _pdf(tmp_path, "Amazon_2026-06-04_30,00EUR.pdf")
    assert _rapprocher(tmp_path, ops)["Amazon_2026-06-04_30,00EUR.pdf"] == \
        [["a"]]


def test_anthropic_reconnu_sous_le_libelle_francise_anthropique(tmp_path):
    """« anthropic » ne commence pas « anthropique » (c ≠ q) : sans
    équivalence, la facture ne trouvait pas son opération (11-12-2026)."""
    ops = [_op("a", "2026-03-02", -20.00, "Anthropique")]
    _pdf(tmp_path, "Anthropic_2026-03-01_20,00EUR.pdf")
    assert _rapprocher(tmp_path, ops)["Anthropic_2026-03-01_20,00EUR.pdf"] == \
        [["a"]]


def test_un_nom_generique_garde_le_rapprochement_d_avant(tmp_path):
    """« Facture_… » ne dit pas le magasin : date et montant suffisent,
    comme avant."""
    ops = [_op("a", "2026-03-02", -120.00, "VERISURE")]
    _pdf(tmp_path, "Facture_2026-03-01_120,00EUR.pdf")
    assert _rapprocher(tmp_path, ops)["Facture_2026-03-01_120,00EUR.pdf"] == \
        [["a"]]


def test_paiement_en_plusieurs_fois_suit_aussi_le_magasin(tmp_path):
    def serie(prefixe, libelle):
        return [_op(f"{prefixe}{i}", d, -25.00, libelle) for i, d in
                enumerate(("2026-05-10", "2026-06-10", "2026-07-10",
                           "2026-08-10"))]
    _pdf(tmp_path, "Amazon_2026-05-10_100,00EUR.pdf")
    # Quatre prélèvements égaux d'un autre organisme : rien.
    assert _rapprocher(tmp_path, serie("v", "VERISURE")) == \
        {"Amazon_2026-05-10_100,00EUR.pdf": []}
    # Les mêmes chez Amazon : le 4 fois est trouvé.
    assert _rapprocher(tmp_path, serie("a", "AMAZON PAYMENTS")) == \
        {"Amazon_2026-05-10_100,00EUR.pdf": [["a0", "a1", "a2", "a3"]]}


def test_achat_groupe_suit_aussi_le_magasin(tmp_path):
    _pdf(tmp_path, "Leclerc_2026-11-03_20,00EUR.pdf")
    _pdf(tmp_path, "Leclerc_2026-11-03_30,00EUR.pdf")
    autre = [_op("v", "2026-11-04", -50.00, "VERISURE")]
    assert all(v == [] for v in _rapprocher(tmp_path, autre).values())
    bon = [_op("l", "2026-11-04", -50.00, "CENTRE LECLERC")]
    assert all(v == [["l"]] for v in _rapprocher(tmp_path, bon).values())
