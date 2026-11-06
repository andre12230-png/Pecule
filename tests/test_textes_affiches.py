"""Contrôle des textes affichés et des boîtes (04/11/2026), écarts X1 à X15.

Chacun de ces tests a été écrit avant la correction et vu en échec.
La plupart lisent les textes dans le code source : c'est là que vivent les
titres et messages des boîtes, qu'on ne peut pas toutes ouvrir en test.
"""
import ast
import re
from pathlib import Path

import comptesbudget

RACINE = Path(comptesbudget.__file__).parent


def _chaines(fichier: Path) -> list[tuple[int, str]]:
    """Toutes les chaînes d'un fichier (parties fixes des f-strings
    comprises), avec leur ligne. Les docstrings sont écartées : ce ne sont
    pas des textes affichés."""
    arbre = ast.parse(fichier.read_text(encoding="utf-8"))
    docs = set()
    for n in ast.walk(arbre):
        if (isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
                           ast.Module)) and n.body
                and isinstance(n.body[0], ast.Expr)
                and isinstance(n.body[0].value, ast.Constant)):
            docs.add(id(n.body[0].value))
    return [(n.lineno, n.value) for n in ast.walk(arbre)
            if isinstance(n, ast.Constant) and isinstance(n.value, str)
            and id(n) not in docs]


def _toutes_les_chaines():
    for fichier in sorted(RACINE.rglob("*.py")):
        for ligne, texte in _chaines(fichier):
            yield f"{fichier.relative_to(RACINE)}:{ligne}", texte


def _titres_de_boites():
    """(endroit, titre) de chaque boîte de message ou de confirmation dont le
    titre est écrit en toutes lettres."""
    for fichier in sorted(RACINE.rglob("*.py")):
        arbre = ast.parse(fichier.read_text(encoding="utf-8"))
        for n in ast.walk(arbre):
            if not isinstance(n, ast.Call) or len(n.args) < 2:
                continue
            f = n.func
            boite = (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name)
                     and f.value.id == "QMessageBox")
            confirmation = isinstance(f, ast.Name) and f.id == "confirmer"
            if (boite or confirmation) and isinstance(n.args[1], ast.Constant):
                yield f"{fichier.relative_to(RACINE)}:{n.lineno}", n.args[1].value


# ── X1. Titres de boîte qui disent de quoi il s'agit ──────────────────────
TITRES_VAGUES = {
    "Archivage", "Archives", "Nettoyage", "Harmoniser", "Doublons", "Export",
    "Exporter", "Restaurer", "Restaurer / fusionner", "Pré-remplir",
    "Reprendre mes données", "Sauvegarde automatique", "Taille du texte",
    "Erreur imprévue",
}


def test_x1_aucun_titre_de_boite_vague():
    fautifs = [f"{ou} « {titre} »" for ou, titre in _titres_de_boites()
               if titre in TITRES_VAGUES]
    assert not fautifs, ", ".join(fautifs)


def test_x1_erreur_inattendue_comme_le_dit_la_charte():
    """La charte : un défaut du programme s'annonce « Erreur inattendue »,
    comme dans erreurs.py ; le filet d'app.py disait « imprévue »."""
    fautifs = [ou for ou, t in _toutes_les_chaines() if "imprévue" in t]
    assert not fautifs, ", ".join(fautifs)


# ── X2. Petites fenêtres de saisie sans « OK » ────────────────────────────
def test_x2_pas_de_fenetre_de_saisie_de_qt_avec_ok():
    """QInputDialog.getText / getItem montrent « OK » : le bouton doit dire
    l'action (« Créer », « Renommer »…)."""
    fautifs = []
    for fichier in sorted(RACINE.rglob("*.py")):
        for i, ligne in enumerate(fichier.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"QInputDialog\.get(Text|Item|Int|Double)\(", ligne):
                fautifs.append(f"{fichier.relative_to(RACINE)}:{i}")
    assert not fautifs, ", ".join(fautifs)


def test_x2_demander_texte_dit_l_action(qapp):
    from PySide6.QtWidgets import QDialogButtonBox
    from comptesbudget.ui.widgets import fenetre_de_saisie
    dlg = fenetre_de_saisie(None, "Nouveau compte", "Nom du compte :", "Créer")
    boites = dlg.findChildren(QDialogButtonBox)
    textes = [b.text().replace("&", "") for bb in boites for b in bb.buttons()]
    assert "Créer" in textes and "OK" not in textes, textes


# ── X3, X4. Messages qui parlent des bons boutons ─────────────────────────
def test_x3_pas_de_repondez_oui_sans_bouton_oui():
    fautifs = [ou for ou, t in _toutes_les_chaines() if "Répondez oui" in t]
    assert not fautifs, ", ".join(fautifs)


def test_x4_sens_de_l_operation_clair():
    fautifs = [ou for ou, t in _toutes_les_chaines()
               if "Revenir au sens" in t or "ressemble à une recette" in t]
    assert not fautifs, ", ".join(fautifs)


# ── X5. Mois abrégés à la française ───────────────────────────────────────
def test_x5_mois_courts_en_francais():
    from comptesbudget.ui.views.bilan import _MOIS_COURTS
    assert "Jun" not in _MOIS_COURTS and "Jul" not in _MOIS_COURTS
    assert "Juin" in _MOIS_COURTS and "Juil" in _MOIS_COURTS


def test_x5_infobulle_du_solde_avec_le_mois_entier():
    """« Fin jun 2026 : … » dans une phrase : le mois s'écrit en entier."""
    from comptesbudget.ui.views.bilan import _fin_de_mois
    assert _fin_de_mois("2026-06") == "Fin juin 2026"
    assert _fin_de_mois("2026-08") == "Fin août 2026"


# ── X6, X7, X8. Capitales, apostrophe, séparateur ─────────────────────────
def test_x6_pas_de_non_en_capitales_dans_une_phrase():
    fautifs = [ou for ou, t in _toutes_les_chaines()
               if re.search(r"\bNON\b", t) and "PRAGMA" not in t]
    assert not fautifs, ", ".join(fautifs)


def test_x7_apostrophe_droite_partout():
    # Une apostrophe courbe seule sert à lire les fichiers importés (on la
    # remplace par la droite) : ce n'est pas un texte affiché.
    fautifs = [ou for ou, t in _toutes_les_chaines() if "’" in t and t != "’"]
    assert not fautifs, ", ".join(fautifs)


def test_x8_pas_de_puce_comme_separateur_dans_le_bilan():
    """Entre deux parties d'une phrase : « · » (charte), pas « • »."""
    fautifs = [f"views/bilan.py:{ligne}"
               for ligne, t in _chaines(RACINE / "ui" / "views" / "bilan.py")
               if "  •  " in t or re.search(r"\S\s+•\s", t)]
    assert not fautifs, ", ".join(fautifs)


# ── X9 à X11. Jargon ──────────────────────────────────────────────────────
def test_x9_fusion_sans_jargon():
    fautifs = [ou for ou, t in _toutes_les_chaines()
               if "propagée" in t or "rien de plus récent que le fichier" in t
               or t in ("appliqué", "appliqués")]
    assert not fautifs, ", ".join(fautifs)


def test_x10_sous_categorie_appelee_nom_pas_libelle():
    fichier = RACINE / "ui" / "views" / "subcategories.py"
    fautifs = [f"subcategories.py:{ligne}" for ligne, t in _chaines(fichier)
               if any(m in t for m in ("même libellé", "seul libellé",
                                        "Appliquer le libellé", "sont cochées",
                                        "mis à blanc"))]
    assert not fautifs, ", ".join(fautifs)


def test_x11_pas_de_casse_a_l_ecran():
    fautifs = [ou for ou, t in _toutes_les_chaines()
               if re.search(r"\bcasse\b", t, re.IGNORECASE)]
    assert not fautifs, ", ".join(fautifs)


# ── X12. Infobulle des Paramètres complète ────────────────────────────────
def test_x12_infobulle_des_parametres_complete():
    textes = [t for _l, t in _chaines(RACINE / "ui" / "main_window.py")
              if t.startswith("Solde et date de départ du compte affiché")]
    assert textes and all("apparence" in t and "taille du texte" in t
                          for t in textes), textes


# ── X13. Export CSV : types accentués comme à l'écran ─────────────────────
def test_x13_export_csv_types_accentues(tmp_path):
    from comptesbudget.export_csv import ecrire_csv_operations
    chemin = tmp_path / "ops.csv"
    ecrire_csv_operations(str(chemin), [
        {"date": "2026-01-05", "libelle": "Loyer", "type": "Prelevement",
         "montant": -100.0},
        {"date": "2026-01-06", "libelle": "Chèque", "type": "Cheque",
         "montant": -20.0},
    ])
    texte = chemin.read_text(encoding="utf-8-sig")
    assert "Prélèvement" in texte and "Chèque" in texte
    assert "Prelevement" not in texte and ";Cheque;" not in texte


# ── X14, X15. Notice et petites abréviations ──────────────────────────────
def test_x14_notice_sans_l_app():
    fichier = RACINE / "ui" / "views" / "notice.py"
    fautifs = [f"notice.py:{ligne}" for ligne, t in _chaines(fichier)
               if re.search(r"\bl'app\b", t, re.IGNORECASE)
               or "...0132" in t or "(ex :" in t]
    assert not fautifs, ", ".join(fautifs)


def test_x15_pas_d_abreviation_dans_les_textes_d_aide():
    fautifs = [ou for ou, t in _toutes_les_chaines()
               if "(auto :" in t or "(ex. " in t]
    assert not fautifs, ", ".join(fautifs)


# ── Suite du 06-11-2026 : choix D1 à D3 et anomalie A1 ──────────────────
# (D4, la catégorie « Logement - maison », est gardée telle quelle : la
# renommer toucherait les données de tous les utilisateurs.)


def test_d1_solde_d_un_nouveau_compte_dit_l_annee(qapp, tmp_path, monkeypatch):
    """« au 1er janvier de l'année de départ » : personne ne sait de quelle
    année il s'agit. La question dit l'année réelle (celle de la date de
    départ donnée au compte)."""
    from comptesbudget.database import Database, date_depart_par_defaut
    import comptesbudget.ui.dialogs as dialogs

    db = Database(str(tmp_path / "t.db"))
    vu = {}
    monkeypatch.setattr(dialogs, "demander_texte",
                        lambda *a, **k: ("Livret A", True))

    def faux_montant(parent, titre, question, *a, **k):
        vu["question"] = question
        return 0.0, False
    monkeypatch.setattr(dialogs, "demander_montant", faux_montant)
    dialogs.ComptesDialog(db).ajouter()
    annee = date_depart_par_defaut()[:4]
    assert f"1er janvier {annee}" in vu["question"]
    assert "année de départ" not in vu["question"]


def test_d2_outils_de_mettre_au_propre_avec_l_article():
    """Lignes de menu : la place ne manque pas, on écrit « Nettoyer les
    catégories » comme le dit déjà l'infobulle du bouton."""
    textes = [t for _, t in _chaines(RACINE / "ui" / "main_window.py")]
    for ancien in ("🧽 Nettoyer catégories", "🔧 Suggérer catégories",
                   "🔖 Ranger sous-catégories", "🔠 Harmoniser libellés",
                   "🔍 Chercher doublons"):
        assert ancien not in textes, ancien
    notice = (RACINE / "ui" / "views" / "notice.py").read_text(encoding="utf-8")
    for ancien in ("Nettoyer catégories", "Suggérer catégories",
                   "Ranger sous-catégories", "Harmoniser libellés",
                   "Chercher doublons"):
        assert ancien not in notice, ancien


def test_d3_pas_de_capitales_d_insistance():
    """« il MANQUE », « il a MANQUÉ », « VIRGULES » : on crie. Le bandeau
    met le mot en gras ; le message d'import l'écrit en minuscules."""
    for fichier in (RACINE / "ui" / "views" / "bilan.py",
                    RACINE / "ui" / "views" / "notice.py",
                    RACINE / "csv_import.py"):
        for ligne, texte in _chaines(fichier):
            for mot in ("MANQUE", "MANQUÉ", "VIRGULES"):
                assert mot not in texte, f"{fichier.name}:{ligne} {texte!r}"


def test_a1_import_qonto_ecrit_les_types_comme_les_autres(tmp_path):
    """L'import Qonto écrivait « Chèque » et « Prélèvement » avec l'accent,
    les autres imports « Cheque » et « Prelevement » : deux lignes
    « Chèque » dans le filtre Type, chacune avec la moitié des chèques."""
    from comptesbudget.csv_import import import_csv
    from comptesbudget.database import Database
    from tests.test_import_qonto import ENTETE_FR, _ligne_fr

    contenu = (ENTETE_FR
               + _ligne_fr("Exécuté", "2026-09-06 00:00:00",
                           "2026-09-05 14:32:10", "-40.0", "PAYEUR EXEMPLE",
                           methode="Chèque")
               + _ligne_fr("Exécuté", "2026-09-07 00:00:00",
                           "2026-09-07 08:00:00", "-30.0", "FOURNISSEUR EXEMPLE",
                           methode="Prélèvement"))
    p = tmp_path / "qonto.csv"
    p.write_bytes(contenu.encode("utf-8"))
    db = Database(str(tmp_path / "t.db"))
    import_csv(str(p), db)
    types = sorted(dict(t)["type"] for t in db.list_tx_avec_archives())
    assert types == ["Cheque", "Prelevement"]


def test_a1_filtre_type_une_seule_ligne_par_type_affiche(qapp, tmp_path):
    """Une base qui contient déjà les deux écritures (import Qonto d'avant
    la correction) : une seule ligne « Chèque » dans le filtre, qui montre
    tous les chèques."""
    from comptesbudget.database import Database
    from comptesbudget.ui.views.operations import OperationsView

    db = Database(str(tmp_path / "t.db"))
    for i, typ in enumerate(("Cheque", "Chèque", "Carte bancaire")):
        db.insert_tx({"id": f"t{i}", "date": "2026-06-0" + str(i + 1),
                      "date_valeur": "", "libelle": f"OP {i}",
                      "libelle_op": f"OP {i}", "reference": "", "type": typ,
                      "categorie": "Divers", "sous_cat": "", "info": "",
                      "montant": -10.0, "pointee": 1})
    vue = OperationsView(db)
    vue.period = "all"
    vue.reload_from_db()
    textes = [vue.optype_filter.itemText(i)
              for i in range(vue.optype_filter.count())]
    assert textes.count("Chèque") == 1
    vue.optype_filter.setCurrentIndex(textes.index("Chèque"))
    vue.refresh()
    assert vue.model.rowCount() == 2
