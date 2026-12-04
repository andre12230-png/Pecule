"""Case « Date de fin » d'une récurrence : le calendrier s'ouvre sur le
mois en cours quand il n'y a pas encore de date de fin.

« Aucune date de fin » est gardé en interne comme le 01/01/1900 (la case
affiche alors « (aucune) »). Le calendrier s'ouvrait donc en janvier 1900 :
il fallait remonter plus de cent vingt ans pour choisir une date
(signalé par un utilisateur le 04/12/2026). Deux fenêtres ont cette case :
la saisie d'une opération (case « Opération récurrente » cochée) et la
fenêtre d'une récurrence.
"""
import pytest
from PySide6.QtCore import QDate, QPoint, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

import comptesbudget.ui.dialogs as module_dialogs
from comptesbudget.ui.dialogs import RecurringDialog, TxDialog


@pytest.fixture(autouse=True)
def questions_posees(monkeypatch):
    """Note la question « Saisie non enregistrée » au lieu d'ouvrir la boîte,
    et répond « Fermer sans enregistrer »."""
    posees = []

    def espion(parent, titre, *args, **kwargs):
        posees.append((type(parent).__name__, titre))
        return True
    monkeypatch.setattr(module_dialogs, "confirmer", espion)
    return posees


def _case_de_fin(fenetre):
    if isinstance(fenetre, TxDialog):
        return fenetre.rec_end
    return fenetre.end_date


def _ouvrir_calendrier(fenetre, case):
    """Ouvre le calendrier de la case comme l'utilisateur : un clic sur la
    petite flèche, au bord droit de la case."""
    if isinstance(fenetre, TxDialog):
        # Les lignes de la récurrence n'apparaissent qu'une fois cochée.
        fenetre.create_recurring.setChecked(True)
    fenetre.show()
    QApplication.processEvents()
    bord = case.rect()
    QTest.mouseClick(case, Qt.LeftButton, Qt.NoModifier,
                     QPoint(bord.width() - 5, bord.height() // 2))
    QApplication.processEvents()
    return case.calendarWidget()


@pytest.mark.parametrize("fabrique", [
    lambda: TxDialog(None, None, ["Revenus"], []),
    lambda: RecurringDialog(None, None, categories=["Revenus"], all_tx=[]),
], ids=["saisie d'une operation", "fenetre d'une recurrence"])
def test_sans_date_de_fin_le_calendrier_s_ouvre_sur_le_mois_en_cours(
        qapp, fabrique):
    fenetre = fabrique()
    case = _case_de_fin(fenetre)
    # Point de départ : aucune date de fin.
    assert case.text() == "(aucune)"

    calendrier = _ouvrir_calendrier(fenetre, case)
    try:
        aujourd_hui = QDate.currentDate()
        assert calendrier.isVisible()
        assert (calendrier.yearShown(), calendrier.monthShown()) == (
            aujourd_hui.year(), aujourd_hui.month())
        # Ouvrir le calendrier sans rien choisir ne doit pas inventer une
        # date de fin.
        assert case.text() == "(aucune)"
    finally:
        calendrier.window().hide()
        QApplication.processEvents()


def test_ouvrir_le_calendrier_sans_choisir_ne_compte_pas_comme_une_saisie(
        qapp, questions_posees):
    """Fermer la fenêtre après avoir seulement regardé le calendrier ne
    demande pas « Saisie non enregistrée »."""
    fenetre = RecurringDialog(None, None, categories=["Revenus"], all_tx=[])
    calendrier = _ouvrir_calendrier(fenetre, fenetre.end_date)
    calendrier.window().hide()
    QApplication.processEvents()
    fenetre.close()
    assert questions_posees == []


def test_une_date_de_fin_deja_choisie_reste_affichee_dans_le_calendrier(qapp):
    """Quand une date de fin existe, le calendrier s'ouvre sur elle, pas sur
    le mois en cours."""
    rec = {"libelle": "LOYER", "montant": -100.0, "categorie": "Logement",
           "frequency": "monthly", "day_of_month": 5,
           "start_date": "2026-01-05", "end_date": "2030-06-05", "actif": 1}
    fenetre = RecurringDialog(None, rec, categories=["Logement"], all_tx=[])
    calendrier = _ouvrir_calendrier(fenetre, fenetre.end_date)
    assert calendrier.isVisible()
    try:
        assert (calendrier.yearShown(), calendrier.monthShown()) == (2030, 6)
    finally:
        calendrier.window().hide()
        QApplication.processEvents()
