"""Comportements (relecture de design du 30/09/2026).

Chacun de ces tests a été écrit avant la correction et vu en échec.
"""
from datetime import date

import pytest
from PySide6.QtCore import Qt

from comptesbudget.database import Database


def _tx(**kw):
    base = {"id": "x", "date": "2026-06-01", "date_valeur": "2026-06-01",
            "libelle": "OP", "libelle_op": "OP", "reference": "", "type": "",
            "categorie": "Non classé", "sous_cat": "", "info": "",
            "montant": -10.0, "pointee": 1}
    base.update(kw)
    return base


@pytest.fixture
def db(tmp_path):
    d = Database(str(tmp_path / "comportements.db"))
    d.set_setting("initial_balance", "1000")
    d.set_setting("initial_date", "2020-01-01")
    jour = date.today().replace(day=1).isoformat()
    d.insert_tx(_tx(id="a", date=jour, date_valeur=jour, categorie="Alimentation",
                    sous_cat="Courses", libelle="Courses", montant=-50.0))
    return d


# ── Sélecteur de période ────────────────────────────────────────────────

# Sous-catégories et Règles auto ne sont plus des onglets (01/10/2026) :
# elles s'ouvrent dans leur propre fenêtre, hors de la barre de période.
SANS_PERIODE = ("prev_view",)


def test_periode_grisee_la_ou_elle_ne_sert_pas(qapp, db):
    """Charte : « Un onglet où la période n'a pas de sens grise le sélecteur
    avec une infobulle qui le dit. » Sous-catégories affichait les totaux de
    tout l'historique sous « Septembre 2026 »."""
    from comptesbudget.ui.main_window import MainWindow
    w = MainWindow(db)
    barre = w.period_bar
    for nom in SANS_PERIODE:
        w.ecrans.setCurrentWidget(getattr(w, nom))
        assert not barre.annee_combo.isEnabled(), nom
        assert not barre.prev_btn.isEnabled(), nom
        assert "pas d'effet" in barre.annee_combo.toolTip(), nom
        # Les raccourcis ne changent pas la période en douce.
        avant = barre.current_period()
        barre._decaler(-1)
        assert barre.current_period() == avant, nom
    w.ecrans.setCurrentWidget(w.ops_view)
    assert barre.annee_combo.isEnabled()
    assert "pas d'effet" not in barre.annee_combo.toolTip()


def test_choix_de_la_date_grise_sur_le_budget(qapp, db):
    """Le Budget compte toujours à la date d'achat : le menu « Date » n'y a
    pas d'effet, il le dit."""
    from comptesbudget.ui.main_window import MainWindow
    w = MainWindow(db)
    w.ecrans.setCurrentWidget(w.budget_view)
    assert w.period_bar.annee_combo.isEnabled()
    assert not w.period_bar.date_mode_combo.isEnabled()
    assert "date d'achat" in w.period_bar.date_mode_combo.toolTip()
    w.ecrans.setCurrentWidget(w.bilan_view)
    assert w.period_bar.date_mode_combo.isEnabled()


# ── États vides ─────────────────────────────────────────────────────────

def _phrases_visibles(vue):
    from PySide6.QtWidgets import QLabel
    return [lbl.text() for lbl in vue.findChildren(QLabel, "etatVide")
            if not lbl.isHidden() and lbl.text()]


def _vues_rafraichies(base):
    from comptesbudget.ui.views.bilan import BilanView
    from comptesbudget.ui.views.budget import BudgetView
    from comptesbudget.ui.views.categories import CategoriesView
    from comptesbudget.ui.views.operations import OperationsView
    from comptesbudget.ui.views.previsionnel import PrevisionnelView
    from comptesbudget.ui.views.rules_view import RulesView
    from comptesbudget.ui.views.subcategories import SubcategoriesView
    vues = {"Bilan": BilanView(base), "Opérations": OperationsView(base),
            "Budget": BudgetView(base), "Catégories": CategoriesView(base),
            "Sous-catégories": SubcategoriesView(base),
            "Règles auto": RulesView(base), "Prévisionnel": PrevisionnelView(base)}
    for vue in vues.values():
        (vue.reload_from_db if hasattr(vue, "reload_from_db") else vue.refresh)()
    return vues


def test_etats_vides_disent_pourquoi_et_comment_commencer(qapp, tmp_path):
    """Charte : « un tableau ou une page sans données affiche une phrase
    centrée, en gris discret, qui dit pourquoi » ; le plugin Design ajoute :
    et comment commencer. Les onglets montraient des grilles vides et des
    graphiques aux axes « … »."""
    vues = _vues_rafraichies(Database(str(tmp_path / "vide.db")))
    for nom, vue in vues.items():
        assert _phrases_visibles(vue), f"{nom} : grille vide sans phrase"
    assert any("Importez" in p for p in _phrases_visibles(vues["Opérations"]))
    assert any("Pré-remplir" in p for p in _phrases_visibles(vues["Prévisionnel"]))


def test_etats_vides_disparaissent_avec_les_donnees(qapp, db):
    vues = _vues_rafraichies(db)
    for nom in ("Opérations", "Sous-catégories"):
        assert not _phrases_visibles(vues[nom]), nom


# ── Cases à cocher des assistants ───────────────────────────────────────

def _assistants(db):
    from comptesbudget.ui.assistants import (
        DuplicatesDialog, GenererEcheancesDialog, HarmonizeDialog,
        HarmonizeLabelsDialog, PrefillRecurringDialog,
    )
    txs = [dict(r) for r in db.list_tx()]
    candidat = {"libelle": "Loyer", "categorie": "Logement - maison",
                "montant": -800.0, "frequency": "monthly", "day_of_month": 5,
                "_months": 6, "_min": -800.0, "_max": -800.0, "_stable": True,
                "_default": True, "sous_cat": "", "type": ""}
    echeance = {"date": date.today().isoformat(), "libelle": "Loyer",
                "montant": -800.0, "categorie": "Logement - maison",
                "sous_cat": "", "type": "", "_deja": False, "_default": True,
                "_passee": False}
    libelle = {"old": "COURSES 123", "new": "Courses", "n": 1,
               "tx_ids": ["a"], "rec_ids": []}
    mois = date.today().strftime("%Y-%m")
    return {
        "Suggérer des catégories": HarmonizeDialog(None, [(txs[0], "Shopping")]),
        "Doublons": DuplicatesDialog(None, txs),
        "Pré-remplir": PrefillRecurringDialog(None, [candidat]),
        "Échéances": GenererEcheancesDialog(None, lambda _m: [echeance], mois, [mois]),
        "Harmoniser les libellés": HarmonizeLabelsDialog(None, [libelle]),
    }


def test_assistants_ont_de_vraies_cases_a_cocher(qapp, db):
    """Un ✔ écrit dans une cellule, et une cellule vide une fois décochée :
    rien ne montrait qu'on pouvait cliquer, et le clavier ne cochait rien.
    Ce sont maintenant des cases de Qt (clic, barre d'espace)."""
    from PySide6.QtTest import QTest
    for nom, dlg in _assistants(db).items():
        it = dlg.model.item(0, 0)
        assert it.isCheckable(), nom
        assert it.text() != "✔", nom
        if nom == "Doublons":
            # Rien n'est coché d'avance (contrôle du 16-12-2026,
            # tests/test_defauts_moyens_16_12.py) : on coche d'abord.
            it.setCheckState(Qt.Checked)
        assert it.checkState() == Qt.Checked, nom
        assert dlg.selected(), nom
        # Au clavier : la barre d'espace décoche la ligne courante.
        dlg.table.setCurrentIndex(dlg.model.index(0, 0))
        QTest.keyClick(dlg.table, Qt.Key_Space)
        assert it.checkState() == Qt.Unchecked, f"{nom} : Espace sans effet"
        assert not dlg.selected(), nom
        dlg._set_all(True)
        assert dlg.selected(), nom


def _pixels_de_contour(widget) -> int:
    """Nombre de pixels de la couleur de contour de la charte (#6F7885)
    dans le rendu du widget."""
    from PySide6.QtGui import QColor
    img = widget.grab().toImage()
    cible = QColor("#6F7885")
    n = 0
    for x in range(img.width()):
        for y in range(img.height()):
            c = img.pixelColor(x, y)
            if (abs(c.red() - cible.red()) < 12 and abs(c.green() - cible.green()) < 12
                    and abs(c.blue() - cible.blue()) < 12):
                n += 1
    return n


def test_case_decochee_a_un_contour_visible(qapp):
    """Sous le style Fusion, une case décochée n'avait qu'un contour pâle,
    invisible dans les listes. Charte : ce qu'on clique tient 3 pour 1 —
    contour #6F7885."""
    from PySide6.QtWidgets import QCheckBox, QRadioButton
    from comptesbudget.app import appliquer_theme_clair
    appliquer_theme_clair(qapp)
    for widget in (QCheckBox(), QRadioButton()):
        widget.resize(20, 20)
        assert _pixels_de_contour(widget) >= 12, type(widget).__name__


def test_notice_limitee_a_110_signes_par_ligne(qapp):
    """Charte : un long texte ne dépasse pas ~110 signes par ligne (780 px).
    La notice en faisait ~150 dans sa fenêtre de 900 px."""
    from PySide6.QtWidgets import QTextBrowser, QTextEdit
    from comptesbudget.ui.views.notice import NoticeView
    vue = NoticeView()
    for texte in vue.findChildren(QTextBrowser):
        assert texte.lineWrapMode() == QTextEdit.FixedPixelWidth
        assert texte.lineWrapColumnOrWidth() <= 780


def test_pre_remplir_garde_accents_et_sigles():
    """Pré-remplir affichait « Edf Electricite » et « Sncf » : le libellé
    était refait depuis une forme sans accents ni majuscules."""
    from comptesbudget.recurring import detect_recurring_candidates
    ops = []
    for i, mois in enumerate(range(1, 7)):
        jour = f"2026-{mois:02d}-05"
        ops.append(_tx(id=f"e{i}", date=jour, date_valeur=jour,
                       libelle="EDF ÉLECTRICITÉ", montant=-84.0))
    libelles = [c["libelle"] for c in detect_recurring_candidates(ops, min_months=3)]
    assert libelles == ["EDF Électricité"], libelles


# ── Menu de gauche et bandeau Encours carte (choix de l'auteur, 01/10) ──

def test_ordre_du_menu_de_gauche(qapp, db):
    """Cadre moderne (13-12-2026) : le nom en tête, le compte, les cinq
    écrans, puis les groupes « Outils » et « Réglages », la version en pied.
    « Nouvelle opération » et « Importer » sont montés en haut de l'écran."""
    from PySide6.QtWidgets import QLabel, QPushButton, QScrollArea
    from comptesbudget.constants import APP_VERSION
    from comptesbudget.ui.main_window import MainWindow
    w = MainWindow(db)
    menu = w.centralWidget().findChild(QScrollArea).widget()
    lignes = []
    for i in range(menu.layout().count()):
        el = menu.layout().itemAt(i).widget()
        if isinstance(el, QPushButton):
            lignes.append(el.text())
        elif isinstance(el, QLabel):
            lignes.append("# " + el.text())
        elif el is not None:
            # Le logo, le bloc du compte, le pied : leurs textes dans l'ordre.
            lignes += ["# " + l.text() for l in el.findChildren(QLabel)
                       if l.text()]
            lignes += [b.text() for b in el.findChildren(QPushButton)]
    assert lignes == [
        "# Pécule", "# Vos comptes et votre budget",
        "# Compte", "Soldes des comptes",
        "Bilan", "Opérations", "Budget", "Catégories", "Prévisionnel",
        "# OUTILS", "Rechercher", "Imprimer…", "Mes données…",
        "# RÉGLAGES", "Règles auto", "Mes comptes", "Paramètres", "Aide…",
        "# v" + APP_VERSION, "À propos", "Quitter"]


def test_sous_menu_sans_l_emoji_de_son_bouton(qapp, db):
    """« 🧹 Nettoyer les catégories » sous « 🧹 Mettre au propre… » se
    confondaient. Depuis le cadre moderne (13-12-2026), les listes du
    bandeau n'ont plus d'émoji du tout : la confusion ne peut revenir."""
    from comptesbudget.ui.main_window import MainWindow
    w = MainWindow(db)
    for menu in (w.menu_imprimer, w.menu_donnees, w.menu_propre, w.menu_aide):
        for action in menu.actions():
            assert action.text()[:1].isalnum(), action.text()


def test_notice_suit_l_ordre_du_menu(qapp, db):
    """Le tableau « Outils du bandeau de gauche » de la Notice range les
    outils dans l'ordre où l'écran les montre (les cinq écrans sont décrits
    au § 3, pas dans ce tableau)."""
    import re
    from PySide6.QtWidgets import QPushButton, QScrollArea
    from comptesbudget.ui.main_window import MainWindow
    from comptesbudget.ui.views import notice
    w = MainWindow(db)
    menu = w.centralWidget().findChild(QScrollArea).widget()
    a_l_ecran = [b.text() for b in menu.findChildren(QPushButton)
                 if b not in w.boutons_ecrans]
    source = open(notice.__file__, encoding="utf-8").read()
    tableau = source.split("<h2>6. Outils du bandeau de gauche</h2>")[1]
    tableau = tableau.split("</table>")[0]
    # Les outils des listes (lignes en retrait) ne sont pas à l'écran.
    dans_la_notice = [t for t in re.findall(r"<tr><td>([^<]+)</td>", tableau)
                      if not t.startswith("&nbsp;")]
    assert dans_la_notice == a_l_ecran
    # Et chaque ligne d'une liste y figure, en retrait, dans le même ordre.
    en_retrait = [t.replace("&nbsp;", "") for t in
                  re.findall(r"<tr><td>([^<]+)</td>", tableau)
                  if t.startswith("&nbsp;")]
    listes = []
    for liste in (w.menu_imprimer, w.menu_donnees):
        for action in liste.actions():
            listes.append(action.text())
            if action.menu() is w.menu_propre:
                listes += [a.text() for a in w.menu_propre.actions()]
    listes += [a.text() for a in w.menu_aide.actions()]
    assert en_retrait == listes


def test_mettre_au_propre_tient_dans_un_bouton(qapp, db):
    """Quatre boutons d'affilée faisaient déborder le menu sur un portable :
    les cinq outils sont rangés dans « Mes données… › Mettre au propre »."""
    from PySide6.QtWidgets import QPushButton, QScrollArea
    from comptesbudget.ui.main_window import MainWindow
    w = MainWindow(db)
    menu = w.centralWidget().findChild(QScrollArea).widget()
    textes = [b.text() for b in menu.findChildren(QPushButton)]
    for ancien in ("Nettoyer les catégories", "Suggérer des catégories",
                   "Harmoniser les libellés", "Chercher les doublons"):
        assert ancien not in textes, ancien
    assert [a.text() for a in w.menu_propre.actions()] == [
        "Nettoyer les catégories", "Suggérer des catégories",
        "Ranger les sous-catégories", "Harmoniser les libellés",
        "Chercher les doublons"]


def test_choix_du_compte_au_debut_des_onglets(qapp, db):
    """Le choix du compte commande tout l'écran : il se lit en premier. Au
    début de la rangée d'onglets depuis le 01/10/2026, il passe en haut du
    bandeau avec le cadre moderne (décision du 12-12-2026). Il ne s'y montre
    qu'avec plusieurs comptes."""
    from PySide6.QtWidgets import QScrollArea
    from comptesbudget.ui.main_window import MainWindow
    w = MainWindow(db)
    menu = w.centralWidget().findChild(QScrollArea).widget()
    coin = w.compte_espace
    assert menu.isAncestorOf(coin) and coin.isAncestorOf(w.compte_combo)
    assert coin.isAncestorOf(w.btn_recap)
    assert w.btn_recap.text() == "Soldes des comptes"
    assert coin.isHidden()                       # un seul compte
    db.add_compte("Livret", 0.0, "2026-01-01")
    w.refresh_all()
    assert not coin.isHidden()


def test_regles_et_sous_categories_quittent_les_onglets(qapp, db):
    """Règles auto et Sous-catégories servent rarement : elles ne sont pas
    des écrans ; elles s'ouvrent depuis le bandeau (Réglages, Mes données… ›
    Mettre au propre), chacune dans sa fenêtre (choix de l'auteur du
    01/10/2026)."""
    from PySide6.QtWidgets import QPushButton, QScrollArea
    from comptesbudget.ui.main_window import MainWindow
    w = MainWindow(db)
    assert [b.text() for b in w.boutons_ecrans] == [
        "Bilan", "Opérations", "Budget", "Catégories", "Prévisionnel"]
    menu = w.centralWidget().findChild(QScrollArea).widget()
    boutons = [b.text() for b in menu.findChildren(QPushButton)]
    # Règles auto juste avant Mes comptes, dans « Réglages ».
    assert boutons.index("Règles auto") + 1 == boutons.index("Mes comptes")
    # Chaque vue vit dans sa fenêtre, rattachée à la fenêtre principale.
    for vue, fenetre in ((w.rules_view, w.fenetre_regles),
                         (w.subs_view, w.fenetre_sous_cats)):
        assert fenetre.isAncestorOf(vue)
        assert fenetre.parent() is w
        assert w.ecrans.indexOf(vue) == -1


def test_fenetre_des_regles_suit_les_changements(qapp, db, monkeypatch):
    """Une règle ajoutée dans sa fenêtre remet à jour la fenêtre principale,
    comme quand c'était un onglet."""
    from comptesbudget.ui.main_window import MainWindow
    w = MainWindow(db)
    appels = []
    monkeypatch.setattr(w, "refresh_all", lambda: appels.append(1))
    # La fenêtre s'ouvre sans attendre de clic : exec() est neutralisé.
    monkeypatch.setattr(w.fenetre_regles, "exec", lambda: 0)
    w.action_regles()
    w.rules_view.rules_changed.emit()
    assert appels


def test_bandeau_carte_allege(qapp, tmp_path):
    """Le bandeau Encours carte alignait cinq lignes de détail : il garde la
    phrase « il reste… » ; le reste passe au survol."""
    from comptesbudget.ui.views.bilan import BilanView
    from comptesbudget.utils import date_debit_differe
    d = Database(str(tmp_path / "carte.db"))
    d.set_setting("initial_balance", "1000")
    d.set_setting("initial_date", "2020-01-01")
    jour = date.today().isoformat()
    d.insert_tx(_tx(id="cb", date=jour, date_valeur=date_debit_differe(jour),
                    type="Carte bancaire", libelle="Achat", montant=-200.0,
                    pointee=0))
    vue = BilanView(d)
    vue.refresh()
    # Depuis le 19-11-2026 (choix de l'auteur), le bout du bandeau ne montre que
    # les paiements en plusieurs fois : la phrase « il reste… » est au survol.
    visible = vue.cb_detail.text()
    assert "Mois précédent" not in visible
    bulle = vue.cb_banner.toolTip()
    assert "il reste" in bulle or "il manque" in bulle
    assert "Mois précédent" in bulle


# ── Haut du Bilan allégé (relecture de design du 01/10/2026) ────────────

def _bilan_du_mois(tmp_path):
    """Un compte avec une échéance encore à passer ce mois-ci : le bandeau
    « Ce mois-ci » a donc quelque chose à dire."""
    from comptesbudget.ui.views.bilan import BilanView
    d = Database(str(tmp_path / "mois.db"))
    d.set_setting("initial_balance", "1000")
    d.set_setting("initial_date", "2020-01-01")
    jour = date.today().isoformat()
    d.insert_tx(_tx(id="edf", date=jour, date_valeur=jour, type="Prelevement",
                    libelle="EDF", montant=-80.0, pointee=0))
    vue = BilanView(d)
    vue.refresh()
    return vue


def _textes_visibles(cadre, sauf=None):
    """Le texte de chaque étiquette visible d'un cadre, sans mise en forme."""
    import re
    from PySide6.QtWidgets import QLabel
    return [re.sub("<[^>]+>", "", l.text()) for l in cadre.findChildren(QLabel)
            if l is not sauf and l.isVisibleTo(cadre)]


def test_verdict_dans_le_bandeau_du_mois(qapp, tmp_path):
    """Le verdict et le bandeau « Ce mois-ci » parlaient du même mois en
    deux bandeaux verts superposés : un seul bandeau les porte."""
    vue = _bilan_du_mois(tmp_path)
    assert vue.mois_banner.isAncestorOf(vue.verdict_banner)
    assert vue.verdict_banner.isVisibleTo(vue)


def test_solde_de_fin_de_mois_dit_une_seule_fois(qapp, tmp_path):
    """« Solde au 31/10 » répétait le chiffre que le verdict donne en gras
    juste au-dessus (charte : un chiffre ne se répète pas)."""
    from comptesbudget.utils import fmt_euro
    vue = _bilan_du_mois(tmp_path)
    fin = fmt_euro(920.0)                      # 1 000 − 80
    assert fin in vue.verdict_banner.text()
    autres = _textes_visibles(vue.mois_banner, sauf=vue.verdict_banner)
    assert not any(fin in t for t in autres), autres


def test_detail_du_mois_au_survol(qapp, tmp_path):
    """Le détail du bandeau « Ce mois-ci » tenait quatre lignes en petits
    caractères : la phrase utile reste, le reste passe au survol, comme
    pour l'Encours carte."""
    vue = _bilan_du_mois(tmp_path)
    visible = vue.mois_detail.text()
    assert "Prochaines" in visible
    assert "survol" in visible
    assert "Solde en banque aujourd'hui" not in visible   # déjà dans la tuile
    assert "Solde en banque aujourd'hui" in vue.mois_detail_complet
    assert "Solde en banque aujourd'hui" in vue.mois_banner.toolTip()


def test_encours_carte_sans_moins_zero(qapp, tmp_path):
    """« Solde prévu fin de mois X moins 0,00 € déjà passés à la carte — il
    reste X » : une soustraction de zéro qui ne dit rien."""
    from datetime import timedelta
    from comptesbudget.ui.views.bilan import BilanView
    from comptesbudget.utils import fmt_euro
    d = Database(str(tmp_path / "carte0.db"))
    d.set_setting("initial_balance", "1000")
    d.set_setting("initial_date", "2020-01-01")
    # Un achat du mois dernier, pas encore prélevé ; rien ce mois-ci.
    achat = (date.today().replace(day=1) - timedelta(days=5)).isoformat()
    prelevement = (date.today() + timedelta(days=3)).isoformat()
    d.insert_tx(_tx(id="cb", date=achat, date_valeur=prelevement,
                    type="Carte bancaire", libelle="Achat", montant=-200.0,
                    pointee=0))
    vue = BilanView(d)
    vue.refresh()
    assert vue.cb_banner.isVisibleTo(vue)
    # La phrase est au survol depuis le 19-11-2026 (choix de l'auteur).
    bulle = vue.cb_banner.toolTip()
    assert "moins " + fmt_euro(0) not in bulle
    assert "il reste" in bulle


# ── Un nom par chose────────────────────────────────────────────────────

def test_operations_parlent_de_mouvement_pas_de_solde(qapp, db):
    """Le compteur des Opérations appelait « solde » la somme des opérations
    affichées, que le Bilan appelle « mouvement »."""
    from comptesbudget.ui.views.operations import OperationsView
    vue = OperationsView(db)
    vue.reload_from_db()
    # Le compteur du haut ne donne plus que le nombre de lignes ; le mouvement
    # est le « Total » du bas, dont la bulle d'aide le nomme.
    texte = vue.lbl_count.text() + " " + vue.lbl_total.toolTip()
    assert "solde" not in texte.lower(), texte
    assert "mouvement" in vue.lbl_total.toolTip().lower(), texte


def test_rapport_dit_a_quelle_date_il_compte(qapp, db):
    """Le Rapport compte à la date d'achat, le Bilan à la date de valeur :
    deux « mouvements » différents pour le même mois, sans explication."""
    from comptesbudget.ui.report import build_monthly_report_html
    html = build_monthly_report_html(db, date.today().strftime("%Y-%m"))
    assert "date d'achat" in html
    assert "Mouvement du mois" in html
    assert "Mouvement net" not in html


# ── Tris et catégorie par défaut (relecture de design du 01/10/2026) ────

def _base_a_trier(tmp_path):
    """Deux catégories, deux sous-catégories et deux récurrences, insérées de
    Z à A pour que l'ordre d'insertion ne fasse pas le tri à leur place."""
    d = Database(str(tmp_path / "tris.db"))
    d.set_setting("initial_balance", "1000")
    d.set_setting("initial_date", "2020-01-01")
    jour = date.today().replace(day=1).isoformat()
    d.insert_tx(_tx(id="t", date=jour, date_valeur=jour, categorie="Transports",
                    sous_cat="Train", libelle="SNCF", montant=-30.0))
    d.insert_tx(_tx(id="a", date=jour, date_valeur=jour, categorie="Alimentation",
                    sous_cat="Courses", libelle="Marché", montant=-20.0))
    for i, libelle in enumerate(("Zinc", "Assurance")):
        d.insert_recurring({
            "id": f"r{i}", "libelle": libelle, "montant": -10.0,
            "categorie": "Alimentation", "sous_cat": "", "type": "",
            "frequency": "monthly", "day_of_month": 5,
            "start_date": jour, "end_date": None, "actif": 1})
    return d


def test_tableaux_ouverts_de_a_a_z(qapp, tmp_path):
    """Catégories, Sous-catégories et les récurrences du Prévisionnel
    s'ouvraient triés de Z à A : l'indicateur de tri de Qt est décroissant
    tant qu'on ne lui dit rien. Budget, lui, partait de A."""
    from comptesbudget.ui.views.categories import CategoriesView
    from comptesbudget.ui.views.previsionnel import PrevisionnelView
    from comptesbudget.ui.views.subcategories import SubcategoriesView
    d = _base_a_trier(tmp_path)

    cats = CategoriesView(d); cats.refresh()
    sous = SubcategoriesView(d); sous.refresh()
    prev = PrevisionnelView(d); prev.refresh()
    premiers = {
        "catégories": cats.cats_table.model().index(0, 0).data(),
        "sous-catégories": sous.table.model().index(0, 0).data(),
        "récurrences": prev.table.model().index(0, 0).data(),
    }
    assert premiers == {"catégories": "Alimentation",
                        "sous-catégories": "Courses",
                        "récurrences": "Assurance"}
    for table in (cats.cats_table, sous.table, prev.table):
        assert table.horizontalHeader().sortIndicatorOrder() == Qt.AscendingOrder


CATEGORIES = ["Abonnements", "Alimentation", "Transports"]


def test_nouvelle_saisie_sans_categorie_imposee(qapp):
    """« Nouvelle opération », « Nouvelle règle » et « Nouvelle opération
    récurrente » proposaient « Abonnements », la première de la liste : une
    saisie validée sans y toucher était classée là sans raison."""
    from comptesbudget.ui.dialogs import RecurringDialog, RuleDialog, TxDialog
    for dlg in (TxDialog(None, None, CATEGORIES, []),
                RuleDialog(None, None, CATEGORIES),
                RecurringDialog(None, None, CATEGORIES, [])):
        assert dlg.cat.currentText() == "", type(dlg).__name__
        assert dlg.cat.count() == len(CATEGORIES)     # la liste reste là
        dlg.deleteLater()


def test_modifier_garde_sa_categorie(qapp):
    """Une modification, elle, rouvre sur la catégorie enregistrée."""
    from comptesbudget.ui.dialogs import RuleDialog
    dlg = RuleDialog(None, {"pattern": "sncf", "categorie": "Transports"},
                     CATEGORIES)
    assert dlg.cat.currentText() == "Transports"
    dlg.deleteLater()


def test_regle_sans_categorie_refusee(qapp, db, monkeypatch):
    """Une règle sans catégorie ne classerait rien : elle est refusée, comme
    un motif trop court."""
    from PySide6.QtWidgets import QDialog, QMessageBox
    from comptesbudget.ui import dialogs
    from comptesbudget.ui.views.rules_view import RulesView
    monkeypatch.setattr(dialogs.RuleDialog, "exec", lambda self: QDialog.Accepted)
    monkeypatch.setattr(dialogs.RuleDialog, "values", lambda self: {
        "pattern": "sncf", "amount": None, "sens": "", "categorie": "",
        "sous_cat": "", "no_overwrite": 0})
    titres = []
    monkeypatch.setattr(QMessageBox, "warning",
                        lambda parent, titre, texte, *a: titres.append(titre))
    vue = RulesView(db)
    vue.new_rule()
    assert titres == ["Catégorie manquante"]
    assert not db.list_rules()


def test_memoriser_sans_categorie_ne_cree_pas_de_regle(qapp, db, monkeypatch):
    """La case Catégorie de la saisie s'ouvre vide : « Mémoriser » cochée sans
    catégorie aurait créé une règle qui classe en « Non classé »."""
    from PySide6.QtWidgets import QMessageBox
    from comptesbudget.ui.suites_saisie import creer_regle
    from comptesbudget.ui.views.operations import OperationsView
    titres = []
    monkeypatch.setattr(QMessageBox, "warning",
                        lambda parent, titre, texte, *a: titres.append(texte))
    # La boîte « Règle créée » attendrait un clic : on la neutralise aussi.
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    vue = OperationsView(db)
    # Traitement commun aux trois écrans depuis l'audit U01 du 04-11-2026.
    creer_regle(vue, db, {"_create_rule": True,
                          "_rule": {"pattern": "sncf", "amount": None},
                          "montant": -30.0, "categorie": "Non classé",
                          "sous_cat": ""})
    assert not db.list_rules()
    assert titres and "bien enregistrée" in titres[0]


# ── Tableaux pleine largeur (relecture de design du 01/10/2026) ─────────

def test_tableaux_occupent_toute_la_largeur(qapp, db):
    """Budget, Sous-catégories, Règles auto et les deux tableaux du
    Prévisionnel avaient toutes leurs colonnes réglées à la main : l'en-tête
    s'arrêtait avant le bord, un bloc blanc à sa droite. Comme Opérations,
    une colonne de texte prend la place restante, et les colonnes de
    chiffres gardent la largeur de leur contenu."""
    from PySide6.QtWidgets import QHeaderView
    from comptesbudget.ui.main_window import MainWindow
    w = MainWindow(db)
    tableaux = {
        "budget": (w.budget_view.table, 3, (1, 2, 4)),   # la barre s'élargit
        "sous-catégories": (w.subs_view.table, 0, (2, 3)),
        "règles": (w.rules_view.table, 0, (1, 2, 5)),
        "récurrences": (w.prev_view.table, 0, (1, 5, 6)),
        "prévisions": (w.prev_view.forecast_table, 1, (0, 2)),
    }
    for vue in (w.budget_view, w.subs_view, w.rules_view, w.prev_view):
        vue.refresh()        # Budget et Sous-catégories réglaient au remplissage
    for nom, (table, etirable, chiffres) in tableaux.items():
        entete = table.horizontalHeader()
        assert entete.sectionResizeMode(etirable) == QHeaderView.Stretch, nom
        for col in chiffres:
            assert (entete.sectionResizeMode(col)
                    == QHeaderView.ResizeToContents), (nom, col)


def _rang_dans_la_page(vue, widget):
    """Rang, dans la colonne principale de la page, de la rangée qui contient
    le widget : plus petit = plus haut à l'écran."""
    lay = vue.layout()
    for i in range(lay.count()):
        item = lay.itemAt(i)
        if item.widget() is widget:
            return i
        # Tableau posé dans une carte (essai de design moderne du Budget,
        # 11-12-2026) : la rangée est celle de la carte.
        if item.widget() is not None and item.widget().isAncestorOf(widget):
            return i
        if item.layout() is not None and item.layout().indexOf(widget) >= 0:
            return i
    raise AssertionError(f"{widget} absent de la page")


def test_boutons_au_dessus_du_tableau(qapp, db):
    """Les boutons étaient en haut dans Opérations et Prévisionnel, en bas
    dans Budget et Sous-catégories, des deux côtés dans Règles auto."""
    from comptesbudget.ui.main_window import MainWindow
    w = MainWindow(db)
    pages = {
        "budget": (w.budget_view, [w.budget_view.btn_ajouter,
                                   w.budget_view.btn_edit]),
        "sous-catégories": (w.subs_view, [w.subs_view.btn_rename,
                                          w.subs_view.btn_clear,
                                          w.subs_view.btn_clean]),
        "règles": (w.rules_view, [w.rules_view.btn_new, w.rules_view.btn_edit,
                                  w.rules_view.btn_del, w.rules_view.btn_apply]),
    }
    for nom, (vue, boutons) in pages.items():
        tableau = _rang_dans_la_page(vue, vue.table)
        for b in boutons:
            assert _rang_dans_la_page(vue, b) < tableau, (nom, b.text())


def test_pas_de_verdict_sans_solde_de_depart(qapp, tmp_path):
    """Audit du 08/10/2026 : sans solde de départ, le bandeau affichait
    « ✅ … aucun découvert prévu », calculé depuis 0 €, à côté de l'alerte
    « Solde de départ non renseigné ». Pas de verdict tant qu'il manque."""
    from comptesbudget.ui.views.bilan import BilanView
    d = Database(str(tmp_path / "neuve.db"))
    jour = date.today().isoformat()
    d.insert_tx(_tx(id="edf", date=jour, date_valeur=jour, type="Prelevement",
                    libelle="EDF", montant=-80.0, pointee=0))
    vue = BilanView(d)
    vue.refresh()
    assert vue.solde_depart_alert.isVisibleTo(vue)
    assert not vue.verdict_banner.isVisibleTo(vue)
    # Le bandeau garde ce qu'il a à dire : l'échéance encore à passer.
    assert vue.mois_ligne.isVisibleTo(vue)


def test_pas_de_cadre_vide_sur_une_base_neuve(qapp, tmp_path):
    """Sans solde ni opération, le bandeau du mois n'a rien à dire : il ne
    reste pas affiché comme un cadre vert vide."""
    from comptesbudget.ui.views.bilan import BilanView
    vue = BilanView(Database(str(tmp_path / "vide.db")))
    vue.refresh()
    assert not vue.mois_banner.isVisibleTo(vue)


def test_periode_vide_conseille_de_changer_de_periode(qapp, tmp_path):
    """Audit du 08/10/2026 : Catégories, Budget et le camembert du Bilan
    disaient « Aucune … sur cette période » sans dire quoi faire. Ils
    conseillent désormais de changer de période (flèches ‹ ›) — quand des
    opérations existent, mais hors de la période affichée."""
    base = Database(str(tmp_path / "ancienne.db"))
    # Une seule opération, bien avant la période affichée (le mois en cours).
    base.insert_tx(_tx(id="vieille", date="2020-01-15",
                       date_valeur="2020-01-15", montant=-25.0))
    vues = _vues_rafraichies(base)
    for nom in ("Catégories", "Budget", "Bilan"):
        # Une période précise (le mois en cours), comme la barre du haut.
        vues[nom].period = date.today().strftime("%Y-%m")
        vues[nom].refresh()
        phrases = _phrases_visibles(vues[nom])
        assert any("‹ ›" in p for p in phrases), nom
        # Pas d'invitation à importer : la base sert déjà.
        assert not any("Importez" in p for p in phrases), nom


def test_budget_vide_nomme_le_bouton_tel_qu_il_apparait(qapp, tmp_path):
    """Le Budget vide citait « ✏️ Définir / modifier le budget », un bouton
    qui s'appelle en réalité « ➕ Ajouter un budget… » (relevé le 03/12/2026).
    La phrase doit nommer le bouton exactement comme à l'écran."""
    from comptesbudget.ui.views.budget import TEXTE_PERIODE_VIDE, BudgetView
    vue = BudgetView(Database(str(tmp_path / "vide.db")))
    assert vue.btn_ajouter.text() in TEXTE_PERIODE_VIDE
    assert "Définir" not in TEXTE_PERIODE_VIDE


def test_base_vide_invite_a_importer_un_releve(qapp, tmp_path):
    """Analyse du 16/10/2026 : sur une base neuve (nouvel utilisateur), le
    graphique des dépenses et les autres états vides conseillaient de
    changer de période avec les flèches ‹ › — aucune période n'aurait rien
    montré. Ils invitent désormais à importer un relevé, bouton nommé."""
    vues = _vues_rafraichies(Database(str(tmp_path / "vide.db")))
    for nom in ("Catégories", "Budget", "Bilan", "Opérations"):
        phrases = _phrases_visibles(vues[nom])
        assert any("Importer un relevé, en haut de l'écran" in p for p in phrases), nom
        assert not any("‹ ›" in p for p in phrases), nom
        assert not any("autre période" in p for p in phrases), nom


def test_impression_sur_base_vide_invite_a_importer(qapp, tmp_path,
                                                     monkeypatch):
    """Même défaut dans le message « rien à imprimer » de l'impression des
    opérations : base vide → importer, pas changer de période."""
    from PySide6.QtWidgets import QMessageBox
    from comptesbudget.ui.main_window import MainWindow
    messages = []
    monkeypatch.setattr(QMessageBox, "information",
                        lambda parent, titre, texte, *a: messages.append(texte))
    w = MainWindow(Database(str(tmp_path / "vide.db")))
    w.action_imprimer_operations()
    assert messages and "Importer un relevé, en haut de l'écran" in messages[-1]
    assert "autre période" not in messages[-1]


def test_les_listes_du_bilan_disent_pourquoi(qapp, tmp_path):
    from PySide6.QtWidgets import QLabel
    vue = _vues_rafraichies(Database(str(tmp_path / "vide.db")))["Bilan"]
    textes = [l.text() for l in vue.list_rev.findChildren(QLabel)]
    assert "— Aucune donnée —" not in textes
    assert any("sur cette période" in t for t in textes)
