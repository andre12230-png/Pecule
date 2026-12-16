"""Bilan : un clic droit sur une catégorie de « Dépenses par catégorie »
affiche les mouvements de cette catégorie sur la période.

Demande de l'auteur du 19/11/2026 (branche d'essai, hors sortie du 01/12).
"""
from datetime import date

from comptesbudget.database import Database


MOIS = date.today().strftime("%Y-%m")
JOUR = date.today().isoformat()


def _tx(id_, montant, libelle, categorie="Courses", jour=JOUR):
    return {"id": id_, "date": jour, "date_valeur": jour, "libelle": libelle,
            "libelle_op": libelle, "reference": "", "type": "",
            "categorie": categorie, "sous_cat": "", "info": "",
            "montant": montant, "pointee": 1}


def _bilan(tmp_path, txs):
    from comptesbudget.ui.views.bilan import BilanView
    db = Database(str(tmp_path / "t.db"))
    for t in txs:
        db.insert_tx(t)
    v = BilanView(db)
    v.period = MOIS
    v.refresh()
    return v


def test_les_mouvements_sont_ceux_de_la_categorie_et_de_la_periode(
        qapp, tmp_path):
    v = _bilan(tmp_path, [
        _tx("a", -40.0, "LIDL"),
        _tx("b", -60.0, "CARREFOUR"),
        _tx("c", -150.0, "LOYER", "Logement"),
        _tx("d", -25.0, "VIEUX LIDL", jour="2020-01-15"),   # autre période
        _tx("e", -10.0, "EXCLU", "Transaction exclue"),
    ])
    lignes = v.mouvements_categorie("Courses")
    assert sorted(t["libelle"] for t in lignes) == ["CARREFOUR", "LIDL"]


def test_la_fenetre_montre_les_lignes_et_le_total(qapp, tmp_path):
    v = _bilan(tmp_path, [
        _tx("a", -40.0, "LIDL"), _tx("b", -60.0, "CARREFOUR"),
        _tx("r", 15.0, "REMBOURSEMENT LIDL")])
    d = v._dialogue_mouvements("Courses")
    assert d.table.rowCount() == 3
    # Le total est celui de la liste du Bilan : dépenses nettes, soit
    # 40 + 60 - 15 = 85 €.
    assert "85,00" in d.total.text()
    assert "Courses" in d.windowTitle()


def _mettre_en_page(liste):
    """Montre la liste hors écran, comme dans la fenêtre : sans cela, Qt ne
    place pas les étiquettes rangées dans un sous-bloc (les barres de la
    répartition), et leur position ne veut rien dire."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication
    # C'est la fenêtre qui se montre (le Bilan entier) : une liste dont le
    # parent reste caché ne s'afficherait pas.
    fenetre = liste.window()
    fenetre.setAttribute(Qt.WA_DontShowOnScreen, True)
    fenetre.resize(1000, 1200)
    fenetre.show()
    for _ in range(3):
        QApplication.processEvents()


def test_la_ligne_sous_le_curseur_donne_sa_categorie(qapp, tmp_path):
    v = _bilan(tmp_path, [_tx("a", -40.0, "LIDL"),
                          _tx("c", -150.0, "LOYER", "Logement")])
    liste = v.repartition
    _mettre_en_page(liste)
    from PySide6.QtWidgets import QLabel
    for cat in ("Courses", "Logement"):
        lbl = next(w for w in liste.findChildren(QLabel) if w.text() == cat)
        assert liste.categorie_a(lbl.mapTo(liste, lbl.rect().center())) == cat


def test_les_listes_ont_un_clic_droit(qapp, tmp_path):
    # La répartition en barres a toujours le sien (test du clic plus bas).
    v = _bilan(tmp_path, [_tx("a", -40.0, "LIDL")])
    assert v.list_rev.menu_categories is True
    assert v.list_top.menu_categories is True      # lignes « N fois » seulement


def test_clic_droit_ouvre_directement_sans_menu(qapp, tmp_path, monkeypatch):
    """Le clic droit sur une ligne émet la demande tout de suite (pas de
    petit menu intermédiaire) ; hors d'une ligne, rien ne se passe."""
    from PySide6.QtCore import QPoint
    from PySide6.QtGui import QContextMenuEvent
    from PySide6.QtWidgets import QLabel, QMenu
    v = _bilan(tmp_path, [_tx("a", -40.0, "LIDL")])
    liste = v.repartition
    _mettre_en_page(liste)
    # Si un menu s'ouvrait, le test échouerait au lieu de bloquer.
    monkeypatch.setattr(QMenu, "exec", lambda *a, **k: (_ for _ in ()).throw(
        AssertionError("un menu a été ouvert")))
    recu = []
    liste.categorie_demandee.connect(recu.append)
    lbl = next(w for w in liste.findChildren(QLabel) if w.text() == "Courses")
    pos = lbl.mapTo(liste, lbl.rect().center())
    liste.contextMenuEvent(QContextMenuEvent(
        QContextMenuEvent.Mouse, pos, liste.mapToGlobal(pos)))
    assert recu == ["Courses"]
    vide = QPoint(liste.width() - 1, liste.height() - 1)
    liste.contextMenuEvent(QContextMenuEvent(
        QContextMenuEvent.Mouse, vide, liste.mapToGlobal(vide)))
    assert recu == ["Courses"]


# ── « Plus grosses dépenses » : détail d'une ligne regroupée ────────────

def _clic_droit_sur(liste, texte):
    from PySide6.QtGui import QContextMenuEvent
    from PySide6.QtWidgets import QLabel
    _mettre_en_page(liste)
    lbl = next(w for w in liste.findChildren(QLabel) if w.text() == texte)
    pos = lbl.mapTo(liste, lbl.rect().center())
    liste.contextMenuEvent(QContextMenuEvent(
        QContextMenuEvent.Mouse, pos, liste.mapToGlobal(pos)))


def test_clic_droit_sur_une_ligne_regroupee_demande_son_detail(
        qapp, tmp_path):
    v = _bilan(tmp_path, [
        _tx("a", -40.0, "Garage Exemple"), _tx("b", -60.0, "GARAGE EXEMPLE "),
        _tx("c", -30.0, "Seul Exemple")])
    recu = []
    v.list_top.categorie_demandee.connect(recu.append)
    # La ligne porte le libellé de sa plus grosse opération.
    _clic_droit_sur(v.list_top, "GARAGE EXEMPLE")
    assert recu == ["GARAGE EXEMPLE"]
    # Une ligne d'une seule opération : rien ne se passe.
    _clic_droit_sur(v.list_top, "Seul Exemple")
    assert recu == ["GARAGE EXEMPLE"]


def test_le_detail_reprend_les_operations_du_regroupement(qapp, tmp_path):
    v = _bilan(tmp_path, [
        _tx("a", -40.0, "Garage Exemple"), _tx("b", -60.0, "GARAGE EXEMPLE "),
        _tx("c", -30.0, "Seul Exemple"),
        _tx("d", -25.0, "Garage Exemple", jour="2020-01-15"),    # autre période
        _tx("e", -10.0, "Garage Exemple", "Transaction exclue"),
        _tx("f", -15.0, "Garage Exemple", "Épargne"),            # hors analyse
        _tx("g", 20.0, "Garage Exemple")])                       # pas une dépense
    d = v._dialogue_detail_libelle("Garage Exemple")
    assert d.table.rowCount() == 2
    assert "100,00" in d.total.text()    # = montant de la ligne du cadre
    assert "Garage Exemple" in d.windowTitle()


def test_le_clic_droit_de_la_repartition_ouvre_la_categorie(
        qapp, tmp_path):
    v = _bilan(tmp_path, [_tx("a", -40.0, "LIDL")])
    recu = []
    v.repartition.categorie_demandee.connect(recu.append)
    _clic_droit_sur(v.repartition, "Courses")
    assert recu == ["Courses"]


# ── « Sources de revenus » : même clic droit que les dépenses ───────────

def test_clic_droit_sur_une_source_de_revenus_ouvre_ses_mouvements(
        qapp, tmp_path):
    v = _bilan(tmp_path, [
        _tx("a", 1000.0, "PAIE EXEMPLE", "Revenus"),
        _tx("b", 500.0, "AUTRE PAIE", "Revenus"),
        _tx("c", -50.0, "REMBOURSE", "Revenus"),   # compte dans sa catégorie
        _tx("d", 200.0, "TRANSFERT", "Virements internes"),
        _tx("e", 300.0, "MISE DE COTE", "Épargne"),   # hors des analyses
        _tx("f", -40.0, "LIDL")])
    recu = []
    v.list_rev.categorie_demandee.connect(recu.append)
    _clic_droit_sur(v.list_rev, "Revenus")
    assert recu == ["Revenus"]
    # Le total de la fenêtre est celui de la ligne du cadre (1 450 €).
    d = v._dialogue_mouvements("Revenus")
    assert d.table.rowCount() == 3
    assert "1 450,00" in d.total.text().replace(" ", " ").replace("\xa0", " ")
    # La fenêtre est ouverte par le même mécanisme que les dépenses.
    assert v.list_rev.menu_categories is True


# ── Bandeau « Encours carte bancaire » : clic droit = détail des achats ──

def _bilan_carte(tmp_path):
    from datetime import timedelta
    from comptesbudget.ui.views.bilan import BilanView
    db = Database(str(tmp_path / "cb.db"))
    db.set_setting("initial_balance", "0")
    db.set_setting("initial_date", "2026-01-01")
    today = date.today()
    prochain = (today.replace(day=1) + timedelta(days=32)).replace(
        day=4).isoformat()
    for id_, lib, montant, pointee in (
            ("ok", "MAGASIN EXEMPLE", -100.0, 1),
            ("cours", "BOUTIQUE EXEMPLE", -40.0, 0)):
        t = _tx(id_, montant, lib)
        t.update(type="Carte bancaire", date_valeur=prochain,
                 pointee=pointee)
        db.insert_tx(t)
    v = BilanView(db)
    v.refresh()
    return v


def test_clic_droit_sur_le_bandeau_carte_ouvre_le_detail(qapp, tmp_path):
    from PySide6.QtCore import QPoint
    v = _bilan_carte(tmp_path)
    assert v.cb_banner.isVisibleTo(v)
    d = v._dialogue_encours_carte()
    assert d.table.rowCount() == 2
    # Même somme que le bandeau : 100 + 40.
    assert "140,00" in d.total.text()
    textes = {d.table.item(i, 1).text() for i in range(2)}
    assert textes == {"MAGASIN EXEMPLE", "BOUTIQUE EXEMPLE"}
    # Une colonne d'état distingue l'annoncé de l'en cours.
    etats = {d.table.item(i, 1).text(): d.table.item(i, 3).text()
             for i in range(2)}
    assert etats["MAGASIN EXEMPLE"] != etats["BOUTIQUE EXEMPLE"]
    # Le clic droit sur le bandeau déclenche bien l'ouverture.
    ouverts = []
    v._voir_encours_carte = lambda *a: ouverts.append(1)
    v.cb_banner.customContextMenuRequested.emit(QPoint(5, 5))
    assert ouverts == [1]


def test_la_colonne_etat_n_est_pas_coupee(qapp, tmp_path):
    from PySide6.QtWidgets import QHeaderView
    v = _bilan_carte(tmp_path)
    d = v._dialogue_encours_carte()
    assert (d.table.horizontalHeader().sectionResizeMode(3)
            == QHeaderView.ResizeToContents)


def test_le_detail_carte_met_en_avant_le_prochain_prelevement(
        qapp, tmp_path):
    """Un paiement en plusieurs fois prélevé plus tard ne gonfle pas le
    chiffre principal : il est celui du prochain prélèvement, le total de
    toutes les lignes passe en petit (demande de l'auteur du 19-11-2026)."""
    from datetime import timedelta
    v = _bilan_carte(tmp_path)
    today = date.today()
    apres = (today.replace(day=1) + timedelta(days=64)).replace(
        day=4).isoformat()
    t = _tx("plus-tard", -30.0, "ECHEANCE EXEMPLE")
    t.update(type="Carte bancaire", date_valeur=apres, pointee=0)
    v.db.insert_tx(t)
    v.refresh()
    d = v._dialogue_encours_carte()
    assert d.table.rowCount() == 3
    assert "140,00" in d.total.text()          # le prochain prélèvement
    assert "170,00" not in d.total.text()
    assert "170,00" in d.note.text()           # tout compris, en petit
    etat = {d.table.item(i, 1).text(): d.table.item(i, 3).text()
            for i in range(3)}
    from comptesbudget.utils import fmt_date_fr
    assert etat["ECHEANCE EXEMPLE"] == f"Prélèvement du {fmt_date_fr(apres)}"


# ── Bout du bandeau carte : seulement les paiements en plusieurs fois ───

def test_bout_du_bandeau_carte_vide_sans_paiement_en_plusieurs_fois(
        qapp, tmp_path):
    v = _bilan_carte(tmp_path)
    assert not v.cb_detail.isVisibleTo(v)
    # La phrase « il reste / il manque » reste lisible au survol.
    assert ("il reste" in v.cb_banner.toolTip()
            or "il manque" in v.cb_banner.toolTip())


def test_bout_du_bandeau_carte_montre_les_paiements_en_plusieurs_fois(
        qapp, tmp_path):
    from datetime import timedelta
    from comptesbudget.utils import fmt_date_fr, fmt_euro
    v = _bilan_carte(tmp_path)
    debut = date.today().replace(day=1)
    echeances = []
    for i, jours in enumerate((64, 96, 128)):
        quand = (debut + timedelta(days=jours)).replace(day=4).isoformat()
        echeances.append(quand)
        t = _tx(f"ech{i}", -30.0, "BOUTIQUE EN 3 FOIS")
        t.update(type="Carte bancaire", date_valeur=quand, pointee=0)
        v.db.insert_tx(t)
    v.refresh()
    assert v.cb_detail.isVisibleTo(v)
    texte = v.cb_detail.text()
    assert "plusieurs fois" in texte
    assert "BOUTIQUE EN 3 FOIS" in texte
    assert f"3 × {fmt_euro(30.0)}" in texte
    # « du 04/.. au 04/.. » : la première et la dernière échéance, et non
    # plus toute la suite (petits défauts du 16-12-2026).
    assert (f"du {fmt_date_fr(echeances[0])[:5]} "
            f"au {fmt_date_fr(echeances[-1])[:5]}") in texte
    assert "il manque" not in texte and "il reste" not in texte


# --- Avec la ventilation (fusion des deux branches, 01-12-2026) -------------
# Une opération ventilée compte dans le Bilan PAR SES PARTS : la fenêtre du
# clic droit doit les montrer aussi, sinon son total ne serait plus égal à la
# ligne du Bilan.

def _ticket_ventile(tmp_path):
    v = _bilan(tmp_path, [_tx("t", -100.0, "HYPER"),
                          _tx("a", -40.0, "LIDL")])
    v.db.enregistrer_parts("t", [
        {"categorie": "Courses", "sous_cat": "", "montant": -70.0, "note": ""},
        {"categorie": "Maison", "sous_cat": "", "montant": -30.0, "note": ""}])
    v.refresh()
    return v


def test_une_operation_ventilee_compte_par_sa_part_dans_la_categorie(
        qapp, tmp_path):
    v = _ticket_ventile(tmp_path)
    courses = {t["libelle"]: t["montant"]
               for t in v.mouvements_categorie("Courses")}
    assert courses == {"HYPER": -70.0, "LIDL": -40.0}
    maison = v.mouvements_categorie("Maison")
    assert [(t["libelle"], t["montant"]) for t in maison] == [("HYPER", -30.0)]


def test_le_total_de_la_fenetre_egale_la_ligne_avec_une_ventilation(
        qapp, tmp_path):
    v = _ticket_ventile(tmp_path)
    assert "110,00" in v._dialogue_mouvements("Courses").total.text()
    assert "30,00" in v._dialogue_mouvements("Maison").total.text()


def test_plus_grosses_depenses_avec_une_operation_ventilee(qapp, tmp_path):
    # Le cadre « Plus grosses dépenses » lit la liste dépliée : le détail
    # d'une ligne regroupée doit lire la même.
    v = _ticket_ventile(tmp_path)
    lignes = v.operations_du_libelle("HYPER")
    assert sorted(t["montant"] for t in lignes) == [-70.0, -30.0]


# --- Lignes qu'on ne retrouve pas dans les Opérations (07-12-2026) ----------
# L'auteur voyait « 04/12/2026 Lidl -2,98 € » dans la fenêtre et ne trouvait
# rien de tel dans la liste des Opérations : c'était la part d'un ticket de
# -151,45 € acheté le 17/11 et prélevé le 04/12 (carte à débit différé). La
# fenêtre doit dire d'où vient la ligne : date d'achat et montant du ticket.

def _texte_libelle(d, libelle):
    lignes = [d.table.item(i, 1).text() for i in range(d.table.rowCount())]
    return next(t for t in lignes if t.startswith(libelle))


def test_une_part_ventilee_dit_le_montant_de_son_ticket(qapp, tmp_path):
    v = _ticket_ventile(tmp_path)
    d = v._dialogue_mouvements("Maison")
    texte = _texte_libelle(d, "HYPER")
    assert "part de -100,00" in texte.replace("\xa0", " ").replace(" ", " ")
    # Le montant de la ligne reste celui de la part, et le total aussi.
    assert "-30,00" in d.table.item(0, 2).text()
    assert "30,00" in d.total.text()
    # Une opération non ventilée garde son libellé tel quel.
    d = v._dialogue_mouvements("Courses")
    assert _texte_libelle(d, "LIDL") == "LIDL"


def test_un_achat_carte_preleve_plus_tard_dit_sa_date_d_achat(
        qapp, tmp_path):
    from datetime import timedelta
    from comptesbudget.utils import fmt_date_fr
    achat = (date.today().replace(day=1) - timedelta(days=10)).isoformat()
    t = _tx("cb", -12.0, "MAGASIN EXEMPLE")
    t.update(type="Carte bancaire", date=achat, date_valeur=JOUR)
    v = _bilan(tmp_path, [t, _tx("p", -5.0, "PRELEVEMENT EXEMPLE")])
    assert v.date_mode == "valeur"
    d = v._dialogue_mouvements("Courses")
    assert f"achat du {fmt_date_fr(achat)}" in _texte_libelle(
        d, "MAGASIN EXEMPLE")
    # Même date d'achat et de valeur : rien n'est ajouté.
    assert _texte_libelle(d, "PRELEVEMENT EXEMPLE") == "PRELEVEMENT EXEMPLE"
    # Une petite note explique la colonne Date.
    assert d.note.isVisibleTo(d) and "prélève" in d.note.text()


def test_le_detail_des_plus_grosses_depenses_dit_aussi_la_part(
        qapp, tmp_path):
    v = _ticket_ventile(tmp_path)
    d = v._dialogue_detail_libelle("HYPER")
    textes = [d.table.item(i, 1).text() for i in range(d.table.rowCount())]
    assert all("part de -100,00" in t.replace("\xa0", " ").replace(" ", " ")
               for t in textes)
