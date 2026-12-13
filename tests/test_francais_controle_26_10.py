"""Contrôle du français du 26-10-2026, lot de Pécule.

Garde les corrections : anglicismes de la notice, pluriels accordés au
nombre, libellés de l'interface. Les textes du site et du README sont
gardés à la fin.
"""
import pathlib
import re

from comptesbudget.database import Database

RACINE = pathlib.Path(__file__).resolve().parent.parent
UI = RACINE / "comptesbudget" / "ui"


def _lire(chemin):
    return chemin.read_text(encoding="utf-8")


# ── Notice ──────────────────────────────────────────────────────────

def test_notice_sans_anglicismes():
    texte = _lire(UI / "views" / "notice.py")
    interdits = [r"\bKPIs?\b", r"[Tt]op dépenses", r"drill-down",
                 r"\bmatchent?\b", r"\bl'app\b", r"\(ex :"]
    fautes = [m for motif in interdits for m in re.findall(motif, texte)]
    assert not fautes, fautes


def test_notice_nomme_les_listes_du_bilan():
    # Les deux listes du Bilan portent ces titres à l'écran (bilan.py) ;
    # « Dépenses par catégorie » est retirée (essai moderne, 10-12-2026).
    texte = " ".join(_lire(UI / "views" / "notice.py").split())
    assert "« Sources de revenus » et « Plus grosses dépenses »" in texte
    assert "« Dépenses par catégorie »" not in texte


def test_notice_phrase_du_bouton_ranger_a_un_sujet():
    texte = _lire(UI / "views" / "notice.py")
    assert "<p>Sous le bouton <b>🧹" not in texte


# ── Interface ───────────────────────────────────────────────────────

def test_frequence_toutes_les_deux_semaines():
    from comptesbudget.constants import FREQUENCIES
    libelle = dict(FREQUENCIES)["biweekly"]
    # « Bimensuel » veut dire deux fois par mois : le libellé se contredisait.
    assert "mensuel" not in libelle.lower()
    assert libelle == "Toutes les deux semaines"


def test_categories_cliquez_sur():
    texte = _lire(UI / "views" / "categories.py")
    assert "Cliquez une catégorie" not in texte
    assert "Cliquez sur une catégorie" in texte


def test_ranger_sous_categories_sans_abreviation():
    texte = _lire(UI / "views" / "subcategories.py")
    assert "op.)" not in texte


def test_archives_accorde_deja_archivee(qapp, tmp_path):
    from comptesbudget.ui.dialogs import ArchivesDialog
    db = Database(str(tmp_path / "t.db"))
    db.set_setting("initial_balance", "1000")
    db.set_setting("initial_date", "2020-01-01")
    db.insert_tx({"id": "v1", "date": "2020-03-01", "date_valeur": "2020-03-01",
                  "libelle": "TEST", "libelle_op": "TEST", "reference": "",
                  "type": "", "categorie": "Alimentation", "sous_cat": "",
                  "info": "", "montant": -100.0, "pointee": 1})
    db.archiver("2020-12-31")
    dlg = ArchivesDialog(db)
    try:
        textes = [dlg.liste.item(i).text() for i in range(dlg.liste.count())]
    finally:
        dlg.deleteLater()
    assert any("1 déjà archivée," in t for t in textes), textes
    assert not any("déjà archivées" in t for t in textes), textes


# ── README et site ──────────────────────────────────────────────────

def test_readme_sans_anglicismes_ni_abreviations():
    texte = _lire(RACINE / "README.md")
    # « KPIs » reste permis dans la partie anglaise du README.
    interdits = [r"Tableau de bord[^|\n]*KPI", r"[Tt]op dépenses", r"drill-down",
                 r"données perso\b", r"`comptes\.db` n'est jamais ouverte"]
    fautes = [m for motif in interdits for m in re.findall(motif, texte)]
    assert not fautes, fautes


def test_site_sans_top_depenses():
    texte = _lire(RACINE / "docs" / "index.html")
    assert not re.search(r"[Tt]op dépenses", texte)


def test_scoop_cent_pour_cent_avec_espace():
    texte = _lire(RACINE / "bucket" / "pecule.json")
    assert not re.search(r"\d%", texte)
