"""Trois défauts trouvés par les vérifications du 27-12-2026, avant la sortie
du 01-01-2027.

1. Impression du Bilan : les tuiles sortaient deux fois, et la carte du mois
   (« Ce mois-ci », « Encours carte ») manquait ou était tronquée.
2. Titre de l'écran en gris discret au lieu de la couleur des titres.
3. Sauvegarde externe ratée (clé pleine, retirée…) : un dossier incomplet
   restait, avec le nom d'une bonne sauvegarde.
"""
import errno
import os
import sqlite3
import stat
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
from PySide6.QtCore import QPoint, QRect
from PySide6.QtWidgets import QFrame

from comptesbudget import sauvegarde_externe as se
from comptesbudget import theme
from comptesbudget.database import Database

QUAND = datetime(2026, 9, 15, 14, 30)


def _op(i, montant, type_="Prélèvement", pointee=1, debit_dans=0):
    """Une opération d'aujourd'hui, débitée dans `debit_dans` jours."""
    jour = date.today().isoformat()
    valeur = (date.today() + timedelta(days=debit_dans)).isoformat()
    return {"id": f"op{i}", "date": jour, "date_valeur": valeur,
            "libelle": f"ESSAI {i}", "libelle_op": "", "reference": "",
            "type": type_, "categorie": "Loisirs", "sous_cat": "", "info": "",
            "montant": montant, "pointee": pointee}


@pytest.fixture
def fenetre(qapp, tmp_path):
    """Une base inventée dont le mois en cours a de quoi remplir les deux
    bandeaux de la carte du mois."""
    from comptesbudget.ui.main_window import MainWindow
    db = Database(str(tmp_path / "t.db"))
    db.set_solde_initial(1000.0, "2026-01-01")
    db.insert_tx(_op(1, 2000.0))
    db.insert_tx(_op(2, -300.0))
    # Une carte à débit différé : sans elle, pas de bandeau « Encours carte ».
    db.insert_tx(_op(3, -40.0, "Carte bancaire", pointee=0, debit_dans=10))
    w = MainWindow(db)
    w.bilan_view.period = f"{date.today():%Y-%m}"
    w.bilan_view.refresh()
    yield w
    w.close()


# ── 1. Impression du Bilan ──────────────────────────────────────────────

@pytest.fixture
def photos(fenetre, monkeypatch):
    """Les zones photographiées, et la place réelle de chaque bloc du Bilan
    au moment des photos, dans le même repère (celui de la page)."""
    from comptesbudget.ui import impression
    zones, places = [], {}
    vraie_photo = impression._photo

    def espion(page, zone, fond):
        zones.append(QRect(zone))
        for nom in ("carteDuMois", "bandeauMois", "bandeauCarte"):
            w = page.findChild(QFrame, nom)
            if w is not None and w.isVisible():
                places[nom] = QRect(w.mapTo(page, QPoint(0, 0)), w.size())
        return vraie_photo(page, zone, fond)

    monkeypatch.setattr(impression, "_photo", espion)
    images = impression.photos_du_bilan(
        fenetre.db, fenetre.bilan_view.period, fenetre.bilan_view.date_mode)
    assert len(images) == len(zones)
    return zones, places


def test_la_carte_du_mois_est_imprimee_en_entier(photos):
    zones, places = photos
    assert set(places) == {"carteDuMois", "bandeauMois", "bandeauCarte"}
    for nom, place in places.items():
        assert any(z.contains(place) for z in zones), (
            f"{nom} n'est en entier sur aucune image : {place}, {zones}")


def test_le_detail_au_survol_est_ecrit_sur_le_papier(fenetre, monkeypatch):
    """Sur le papier, rien ne se survole : le détail de l'encours carte doit
    s'y lire, alors que l'écran le garde pour l'infobulle."""
    from comptesbudget.ui.views import bilan
    vues = []
    vrai_close = bilan.BilanView.close

    def espion(vue):
        vues.append((vue.cb_detail.isVisible(), vue.cb_detail.text(),
                     vue.cb_detail_complet))
        return vrai_close(vue)
    monkeypatch.setattr(bilan.BilanView, "close", espion)
    from comptesbudget.ui.impression import photos_du_bilan
    photos_du_bilan(fenetre.db, fenetre.bilan_view.period,
                    fenetre.bilan_view.date_mode)
    (visible, texte, complet), = vues
    assert complet.strip() and visible and texte == complet


def test_aucun_morceau_du_bilan_n_est_imprime_deux_fois(photos):
    zones, _ = photos
    # Chaque zone déborde de 6 px autour de son bloc : c'est de l'air.
    coeurs = [z.adjusted(6, 6, -6, -6) for z in zones]
    for i, a in enumerate(coeurs):
        for b in coeurs[i + 1:]:
            assert not a.intersects(b), f"{a} et {b} montrent le même endroit"


# ── 2. Titre de l'écran ─────────────────────────────────────────────────

@pytest.mark.parametrize("nom", ["clair", "sombre"])
def test_le_titre_de_l_ecran_a_la_couleur_des_titres(qapp, tmp_path, nom):
    from comptesbudget.app import appliquer_theme, appliquer_theme_clair
    from comptesbudget.ui.main_window import MainWindow
    theme.choisir_theme(nom)
    appliquer_theme(qapp)
    try:
        w = MainWindow(Database(str(tmp_path / "c.db")))
        try:
            w.titre_ecran.ensurePolished()
            w.phrase_ecran.ensurePolished()
            titre = w.titre_ecran.palette().windowText().color().name()
            phrase = w.phrase_ecran.palette().windowText().color().name()
            assert titre.upper() == theme.T["moderne_titre"].upper()
            # La phrase dessous reste discrète.
            assert phrase.upper() == theme.T["moderne_discret"].upper()
        finally:
            w.close()
    finally:
        theme.choisir_theme("clair")
        appliquer_theme_clair(qapp)


# ── 3. Sauvegarde externe ratée ─────────────────────────────────────────

@pytest.fixture
def sauvegarde(tmp_path):
    """Lance une sauvegarde de deux fichiers et d'un dossier de factures."""
    donnees, cle = tmp_path / "donnees", tmp_path / "cle"
    (donnees / "pieces").mkdir(parents=True)
    cle.mkdir()
    base = donnees / "comptes.db"
    conn = sqlite3.connect(base)
    conn.execute("CREATE TABLE t (x)")
    conn.commit()
    conn.close()
    (donnees / "pieces" / "facture.pdf").write_bytes(b"%PDF essai")

    def lancer():
        return se.sauvegarder([base], cle, donnees, "Pécule", "1.0", QUAND,
                              dossiers=[donnees / "pieces"])
    return lancer, cle, donnees


def _disque_plein(*_args, **_kw):
    raise OSError(errno.ENOSPC, "No space left on device")


def test_cle_pleine_ne_laisse_aucun_dossier(sauvegarde, monkeypatch):
    lancer, cle, _ = sauvegarde
    monkeypatch.setattr(se.shutil, "copytree", _disque_plein)
    with pytest.raises(se.SauvegardeImpossible, match="pleine"):
        lancer()
    assert list(cle.iterdir()) == []


def test_cle_pleine_pendant_les_factures_se_dit_en_francais(
        sauvegarde, monkeypatch):
    """Pour un dossier, Python réunit les erreurs dans une liste technique en
    anglais : elle ne doit pas arriver telle quelle à l'écran."""
    lancer, cle, _ = sauvegarde

    def copie(source, dest, **_kw):
        if Path(source).suffix == ".pdf":
            _disque_plein()
        return vraie_copie(source, dest)
    vraie_copie = se.shutil.copy2
    monkeypatch.setattr(se.shutil, "copy2", copie)
    # copytree a retenu la vraie copy2 à sa définition : on lui donne la nôtre.
    vrai_copytree = se.shutil.copytree
    monkeypatch.setattr(se.shutil, "copytree", lambda s, d: vrai_copytree(
        s, d, copy_function=copie))
    with pytest.raises(se.SauvegardeImpossible, match="pleine") as erreur:
        lancer()
    message = str(erreur.value)
    assert "Errno" not in message and "No space" not in message, message
    assert "[" not in message, message
    assert list(cle.iterdir()) == []


def test_copie_abimee_ne_laisse_aucun_dossier(sauvegarde, monkeypatch):
    lancer, cle, _ = sauvegarde
    monkeypatch.setattr(
        se.shutil, "copy2", lambda _s, d: Path(d).write_bytes(b"abime"))
    with pytest.raises(se.SauvegardeImpossible, match="ne correspond pas"):
        lancer()
    assert list(cle.iterdir()) == []


def test_un_fichier_en_lecture_seule_s_efface_aussi(sauvegarde, monkeypatch):
    """copy2 recopie aussi « lecture seule » : Windows refuse alors l'effacement."""
    lancer, cle, donnees = sauvegarde
    os.chmod(donnees / "comptes.db", stat.S_IREAD)
    monkeypatch.setattr(se.shutil, "copytree", _disque_plein)
    try:
        with pytest.raises(se.SauvegardeImpossible):
            lancer()
        assert list(cle.iterdir()) == []
    finally:
        os.chmod(donnees / "comptes.db", stat.S_IREAD | stat.S_IWRITE)


def test_un_reste_impossible_a_effacer_se_dit_incomplet(sauvegarde, monkeypatch):
    """Clé retirée en pleine copie : rien ne peut être effacé. Le dossier ne
    doit pas porter le nom d'une bonne sauvegarde, et le message le dit."""
    lancer, cle, _ = sauvegarde
    monkeypatch.setattr(se.shutil, "copytree", _disque_plein)
    monkeypatch.setattr(se.shutil, "rmtree", lambda *a, **k: None)
    with pytest.raises(se.SauvegardeImpossible, match="incomplète"):
        lancer()
    noms = [d.name for d in cle.iterdir()]
    assert len(noms) == 1 and "incomplète" in noms[0], noms


def test_une_ancienne_sauvegarde_n_est_jamais_effacee(sauvegarde, monkeypatch):
    lancer, cle, _ = sauvegarde
    bonne, _ = lancer()
    avant = sorted(p.relative_to(cle) for p in cle.rglob("*"))
    monkeypatch.setattr(se.shutil, "copytree", _disque_plein)
    with pytest.raises(se.SauvegardeImpossible):
        lancer()
    assert sorted(p.relative_to(cle) for p in cle.rglob("*")) == avant
    assert (bonne / "pieces" / "facture.pdf").is_file()


def test_une_sauvegarde_reussie_garde_son_nom(sauvegarde):
    lancer, cle, _ = sauvegarde
    cible, _ = lancer()
    assert cible.name == "Sauvegarde Pécule 2026-09-15 14h30"
    assert [d.name for d in cle.iterdir()] == [cible.name]


def test_renommage_final_refuse(sauvegarde, monkeypatch):
    """Un antivirus qui tient le dossier empêche de le renommer : la
    sauvegarde n'est pas annoncée réussie sous un nom qui n'existe pas."""
    lancer, cle, _ = sauvegarde

    def refuse(self, _cible):
        raise PermissionError(errno.EACCES, "Accès refusé")
    monkeypatch.setattr(Path, "rename", refuse)
    monkeypatch.setattr("time.sleep", lambda _s: None)
    with pytest.raises(se.SauvegardeImpossible):
        lancer()
    assert not (cle / "Sauvegarde Pécule 2026-09-15 14h30").exists()
