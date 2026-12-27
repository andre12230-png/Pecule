"""Démarrage plus court (27-12-2026).

Trois causes de lenteur, chacune gardée ici : les écrans cachés remplis
d'avance alors qu'ils se remplissent de nouveau à l'ouverture, le repérage des
étiquettes qui examinait les milliers d'événements de la construction, et le
calcul des échéances, qui relisait tout l'historique pour chaque mois."""
import inspect
from datetime import date

import pytest
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import (
    QDialog, QFormLayout, QLabel, QLineEdit, QTableView,
)

from comptesbudget import app as module_app
from comptesbudget import recurring
from comptesbudget.database import Database
from comptesbudget.ui import habillage
from comptesbudget.ui import main_window as module_fenetre
from comptesbudget.ui.main_window import MainWindow


# ── Repérage des étiquettes, en pause pendant la construction ──────────────
def _fenetre_avec_etiquette():
    fenetre = QDialog()
    formulaire = QFormLayout(fenetre)
    etiquette = QLabel("Date :")
    formulaire.addRow(etiquette, QLineEdit())
    return fenetre, etiquette


@pytest.fixture
def habille(qapp):
    module_app.appliquer_theme(qapp)
    return qapp


def test_le_reperage_se_met_en_pause_puis_reprend(habille):
    with habillage.reperage_suspendu(habille):
        pendant, etiquette_pendant = _fenetre_avec_etiquette()
        pendant.show()
    assert etiquette_pendant.property("etiquette") is not True
    apres, etiquette_apres = _fenetre_avec_etiquette()
    apres.show()
    assert etiquette_apres.property("etiquette") is True


def test_le_reperage_reprend_meme_apres_une_erreur(habille):
    with pytest.raises(ValueError):
        with habillage.reperage_suspendu(habille):
            raise ValueError
    fenetre, etiquette = _fenetre_avec_etiquette()
    fenetre.show()
    assert etiquette.property("etiquette") is True


def test_la_fenetre_principale_se_construit_reperage_en_pause():
    source = inspect.getsource(module_app.main)
    assert (source.index("with reperage_suspendu(app):")
            < source.index("MainWindow(db, ecrans_a_la_demande=True)"))


# ── Calcul des échéances ───────────────────────────────────────────────────
def _operation(jour, libelle="LOYER", montant=-500.0, **autres):
    return {"date": jour, "date_valeur": jour, "libelle": libelle,
            "montant": montant, "type": "Prélèvement", **autres}


LOYER = {"id": "r1", "actif": 1, "libelle": "Loyer", "montant": -500.0,
         "frequency": "monthly", "start_date": "2026-01-05",
         "categorie": "Logement"}


def test_les_operations_hors_du_mois_ne_sont_pas_examinees(monkeypatch):
    """Des années d'historique ne doivent pas ralentir le calcul d'un mois :
    seules les opérations proches du mois demandé sont regardées de près."""
    vus = []
    vrai = recurring.est_paiement_carte
    monkeypatch.setattr(recurring, "est_paiement_carte",
                        lambda t: vus.append(t) or vrai(t))
    txs = ([_operation(f"20{a}-06-05") for a in range(10, 26)]
           + [_operation("2026-06-05")])
    lignes = recurring.echeances_du_mois([LOYER], txs, 2026, 6,
                                         aujourdhui=date(2026, 6, 10))
    assert [e["_deja"] for e in lignes] == [True]
    assert len(vus) == 1


def test_un_libelle_n_est_normalise_qu_une_fois(monkeypatch):
    """Les mêmes libellés reviennent à chaque mois calculé."""
    recurring._recurring_norm_label.cache_clear()
    vus = []
    vrai = recurring.deaccent
    monkeypatch.setattr(recurring, "deaccent",
                        lambda s: vus.append(s) or vrai(s))
    for mois in (5, 6, 7):
        recurring.echeances_du_mois([LOYER], [_operation("2026-06-05")],
                                    2026, mois, aujourdhui=date(2026, 6, 10))
    assert sorted(set(vus)) == sorted(vus)


@pytest.mark.parametrize("operation, mois, soldee", [
    # Date d'achat hors du mois, date de valeur dedans : un prélèvement compte…
    (_operation("2026-05-20", date_valeur="2026-06-05"), 6, True),
    # … mais pas un achat carte, dont seule la date d'achat compte.
    (_operation("2026-05-20", date_valeur="2026-06-05",
                type="Carte bancaire"), 6, False),
    # Sans date de valeur, ou sans date du tout.
    (_operation("2026-06-05", date_valeur=None), 6, True),
    (_operation("", date_valeur=""), 6, False),
    (_operation(None, date_valeur=None), 6, False),
])
def test_le_tri_par_date_ne_change_pas_le_resultat(operation, mois, soldee):
    lignes = recurring.echeances_du_mois([LOYER], [operation], 2026, mois,
                                         aujourdhui=date(2026, 6, 10))
    assert [e["_deja"] for e in lignes] == [soldee]


# ── Écrans remplis à l'ouverture ───────────────────────────────────────────
@pytest.fixture
def base(tmp_path):
    db = Database(str(tmp_path / "comptes.db"))
    aujourdhui = date.today().isoformat()
    for i, (libelle, montant, categorie) in enumerate((
            ("COURSES", -50.0, "Alimentation"),
            ("PLEIN", -60.0, "Transports"),
            ("SALAIRE", 2000.0, "Revenus"))):
        db.insert_tx({"id": f"t{i}", "date": aujourdhui,
                      "date_valeur": aujourdhui, "libelle": libelle,
                      "libelle_op": libelle, "reference": "", "type": "",
                      "categorie": categorie, "sous_cat": "Essai", "info": "",
                      "montant": montant, "pointee": 0})
    db.insert_recurring({"id": "r1", "libelle": "Loyer", "montant": -500.0,
                         "categorie": "Logement", "sous_cat": "", "type": "",
                         "frequency": "monthly", "day_of_month": 5,
                         "start_date": "2026-01-05", "end_date": None,
                         "actif": 1})
    db.set_budget("Alimentation", 300.0)
    yield db
    db.conn.close()


def _contenu(vue):
    """Tout ce que montrent les tableaux et les étiquettes d'un écran."""
    # Les lignes remplacées par un second remplissage sont d'abord détruites :
    # elles ne sont plus à l'écran, mais restaient dans la liste.
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    tableaux = []
    for t in vue.findChildren(QTableView):
        m = t.model()
        if m is not None:
            tableaux.append([[m.index(r, c).data() for c in range(m.columnCount())]
                             for r in range(m.rowCount())])
    return tableaux, [e.text() for e in vue.findChildren(QLabel)]


def _fenetre(db, **options):
    return MainWindow(db, **options)


def test_au_lancement_les_ecrans_caches_attendent(qapp, base):
    w = _fenetre(base, ecrans_a_la_demande=True)
    assert w.ops_view.transactions == []
    assert w.prev_view.model.rowCount() == 0


def test_chaque_ecran_ouvert_montre_la_meme_chose(qapp, base):
    """Même contenu, au mot près, que la fenêtre remplie d'avance."""
    pleine = _fenetre(base)
    allegee = _fenetre(base, ecrans_a_la_demande=True)
    assert _contenu(allegee.bilan_view) == _contenu(pleine.bilan_view)
    for i in range(1, pleine.ecrans.count()):
        pleine.ecrans.setCurrentIndex(i)
        allegee.ecrans.setCurrentIndex(i)
        attendu = _contenu(pleine.ecrans.widget(i))
        assert any(attendu[0]), "écran sans données : le test ne prouve rien"
        assert _contenu(allegee.ecrans.widget(i)) == attendu


@pytest.mark.parametrize("action, vue, fenetre", [
    ("action_sous_categories", "subs_view", "fenetre_sous_cats"),
    ("action_regles", "rules_view", "fenetre_regles")])
def test_les_fenetres_du_bandeau_se_remplissent(qapp, base, monkeypatch,
                                                action, vue, fenetre):
    pleine = _fenetre(base)
    allegee = _fenetre(base, ecrans_a_la_demande=True)
    monkeypatch.setattr(QDialog, "exec", lambda self: 0)
    getattr(allegee, action)()
    assert _contenu(getattr(allegee, vue)) == _contenu(getattr(pleine, vue))


def test_imprimer_les_operations_sans_ouvrir_leur_ecran(qapp, base,
                                                       monkeypatch):
    """Imprimer dès le lancement ne doit pas répondre « rien à imprimer »."""
    vus = []

    class Apercu:
        def __init__(self, _parent, _db, vue):
            vus.append(len(vue.filtered))

        def exec(self):
            return 0
    monkeypatch.setattr(module_fenetre, "ApercuOperations", Apercu)
    w = _fenetre(base, ecrans_a_la_demande=True)
    w.action_imprimer_operations()
    assert vus == [3]


def test_un_changement_remplit_tous_les_ecrans(qapp, base):
    w = _fenetre(base, ecrans_a_la_demande=True)
    w.refresh_all()
    assert len(w.ops_view.transactions) == 3
    assert w.prev_view.model.rowCount() == 1


def test_la_fenetre_garde_la_meme_largeur_minimale(qapp, base):
    """Le contrôle « taille du texte trop grande » s'appuie dessus."""
    assert (_fenetre(base, ecrans_a_la_demande=True).minimumSizeHint().width()
            == _fenetre(base).minimumSizeHint().width())
