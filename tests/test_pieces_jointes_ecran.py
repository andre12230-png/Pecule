"""Pièces jointes : ce qu'on voit et ce qu'on clique dans l'onglet Opérations
(clic droit, 📎 devant le libellé, fenêtre « Rapprocher des factures »)."""
from PySide6.QtCore import Qt

from comptesbudget.database import Database


def _tx(**kw):
    base = {
        "id": "x", "date": "2026-06-10", "date_valeur": "2026-06-10",
        "libelle": "AMAZON", "libelle_op": "AMAZON", "reference": "",
        "type": "", "categorie": "Non classé", "sous_cat": "", "info": "",
        "montant": -30.00, "pointee": 0,
    }
    base.update(kw)
    return base


def _vue(tmp_path, *operations):
    from comptesbudget.ui.views.operations import OperationsView

    (tmp_path / "donnees").mkdir()      # la base et « pieces » vivent ici
    db = Database(str(tmp_path / "donnees" / "ecran.db"))
    for t in operations:
        db.insert_tx(t)
    vue = OperationsView(db)
    vue.period = "all"
    vue.reload_from_db()
    return db, vue


def _pdf(dossier, nom="facture.pdf", contenu=b"%PDF-1.4 exemple"):
    f = dossier / nom
    f.write_bytes(contenu)
    return f


def _intitules(vue):
    return [a.text() for a in vue._construire_menu().actions()]


def test_menu_propose_joindre_pour_une_seule_operation(qapp, tmp_path):
    db, vue = _vue(tmp_path, _tx(id="a"), _tx(id="b", montant=-5.0))
    vue.table.selectRow(0)
    assert any("Joindre une facture" in t for t in _intitules(vue))
    assert not any("Ouvrir" in t or "Retirer" in t for t in _intitules(vue))
    vue.table.selectAll()                       # plusieurs lignes
    assert not any("Joindre une facture" in t for t in _intitules(vue))


def test_le_trombone_et_les_entrees_apparaissent_apres_jonction(qapp, tmp_path):
    db, vue = _vue(tmp_path, _tx(id="a"))
    assert not vue.model.item(0, 3).text().startswith("📎")
    db.ajouter_piece("a", _pdf(tmp_path))
    vue.reload_from_db()
    assert vue.model.item(0, 3).text() == "📎 AMAZON"
    vue.table.selectRow(0)
    assert any("Ouvrir" in t and "facture.pdf" in t for t in _intitules(vue))
    assert any("Retirer" in t and "facture.pdf" in t for t in _intitules(vue))
    # La recherche porte sur le vrai libellé, pas sur « 📎 AMAZON ».
    assert vue.transactions[0]["libelle"] == "AMAZON"


def test_joindre_facture_copie_le_fichier_choisi(qapp, tmp_path, monkeypatch):
    from comptesbudget.ui.views import operations
    db, vue = _vue(tmp_path, _tx(id="a"))
    source = _pdf(tmp_path)
    monkeypatch.setattr(operations.QFileDialog, "getOpenFileName",
                        lambda *a, **k: (str(source), ""))
    vue.table.selectRow(0)
    vue.joindre_facture()
    assert [p["nom"] for p in db.pieces_de("a")] == ["facture.pdf"]
    assert vue.model.item(0, 3).text().startswith("📎")


def test_joindre_facture_renoncer_ne_change_rien(qapp, tmp_path, monkeypatch):
    from comptesbudget.ui.views import operations
    db, vue = _vue(tmp_path, _tx(id="a"))
    monkeypatch.setattr(operations.QFileDialog, "getOpenFileName",
                        lambda *a, **k: ("", ""))
    vue.table.selectRow(0)
    vue.joindre_facture()
    assert db.pieces_de("a") == []


def test_ouvrir_facture_ouvre_la_copie(qapp, tmp_path, monkeypatch):
    from comptesbudget.ui.views import operations
    db, vue = _vue(tmp_path, _tx(id="a"))
    db.ajouter_piece("a", _pdf(tmp_path))
    ouverts = []
    monkeypatch.setattr(operations.QDesktopServices, "openUrl",
                        lambda url: ouverts.append(url.toLocalFile()) or True)
    vue.ouvrir_facture(db.pieces_de("a")[0])
    assert len(ouverts) == 1
    assert ouverts[0].replace("\\", "/").endswith("facture.pdf")
    assert "pieces" in ouverts[0]               # la copie, pas l'original


def test_retirer_facture_demande_confirmation(qapp, tmp_path, monkeypatch):
    from comptesbudget.ui.views import operations
    db, vue = _vue(tmp_path, _tx(id="a"))
    source = _pdf(tmp_path)
    db.ajouter_piece("a", source)
    piece = db.pieces_de("a")[0]

    questions = []
    monkeypatch.setattr(operations, "confirmer",
                        lambda *a, **k: questions.append((a, k)) or False)
    vue.retirer_facture(piece)                  # « Garder »
    assert len(db.pieces_de("a")) == 1
    assert questions and questions[0][1].get("danger") is True

    monkeypatch.setattr(operations, "confirmer", lambda *a, **k: True)
    vue.retirer_facture(piece)
    assert db.pieces_de("a") == []
    assert source.exists()                      # l'original reste


def test_fenetre_de_rapprochement_propose_et_joint(qapp, tmp_path):
    from comptesbudget.ui.dialogs_pieces import (
        COL_COCHE, COL_OPERATION, RapprocherFacturesDialog,
    )
    db, vue = _vue(
        tmp_path,
        _tx(id="seul", date="2026-06-10", montant=-30.00),
        _tx(id="d1", date="2026-07-02", montant=-15.00),
        _tx(id="d2", date="2026-07-03", montant=-15.00))
    dossier = tmp_path / "factures"
    dossier.mkdir()
    _pdf(dossier, "Amazon_2026-06-04_30,00EUR.pdf", b"1")     # un candidat
    _pdf(dossier, "Amazon_2026-07-01_15,00EUR.pdf", b"2")     # deux candidats
    _pdf(dossier, "Amazon_2026-01-01_90,00EUR.pdf", b"3")     # aucun

    dlg = RapprocherFacturesDialog(None, db, dossier)
    lignes = {dlg.table.item(i, 1).text(): i for i in range(3)}
    un = lignes["Amazon_2026-06-04_30,00EUR.pdf"]
    deux = lignes["Amazon_2026-07-01_15,00EUR.pdf"]
    aucun = lignes["Amazon_2026-01-01_90,00EUR.pdf"]

    # Un seul candidat : coché d'avance. Deux : pas coché, rien choisi pour lui.
    assert dlg.table.item(un, COL_COCHE).checkState() == Qt.Checked
    assert dlg.table.item(deux, COL_COCHE).checkState() == Qt.Unchecked
    assert dlg.table.cellWidget(deux, COL_OPERATION).currentData() is None
    assert not dlg.table.cellWidget(aucun, COL_OPERATION).isEnabled()
    assert dlg._choix() == [(str(dossier / "Amazon_2026-06-04_30,00EUR.pdf"),
                             ["seul"])]

    # L'utilisateur tranche la ligne ambiguë : elle part au second candidat.
    dlg.table.item(deux, COL_COCHE).setCheckState(Qt.Checked)
    combo = dlg.table.cellWidget(deux, COL_OPERATION)
    combo.setCurrentIndex(combo.findData("d2"))
    dlg.joindre()
    assert dlg.nb_jointes == 2
    assert len(db.pieces_de("seul")) == 1
    assert len(db.pieces_de("d2")) == 1
    assert db.pieces_de("d1") == []
    dlg.deleteLater()


def test_fenetre_paiement_en_4_fois_joint_chaque_echeance(qapp, tmp_path):
    from comptesbudget.ui.dialogs_pieces import (
        COL_COCHE, COL_OPERATION, RapprocherFacturesDialog,
    )
    dates = ["2026-06-01", "2026-07-03", "2026-08-03", "2026-08-29"]
    db, vue = _vue(tmp_path, *[_tx(id=f"e{i}", date=d, montant=-25.50)
                               for i, d in enumerate(dates, 1)])
    dossier = tmp_path / "factures"
    dossier.mkdir()
    _pdf(dossier, "Amazon_2026-06-01_100,00EUR.pdf")
    dlg = RapprocherFacturesDialog(None, db, dossier)
    assert dlg.table.item(0, COL_COCHE).checkState() == Qt.Checked
    texte = dlg.table.cellWidget(0, COL_OPERATION).currentText()
    assert "Payée en 4 fois" in texte
    assert "2,00" in texte                      # les frais sont dits
    dlg.joindre()
    for i in range(1, 5):
        assert len(db.pieces_de(f"e{i}")) == 1
    assert dlg.nb_jointes == 1                  # une facture
    dlg.deleteLater()


def test_fenetre_complete_un_4_fois_commence_a_la_main(qapp, tmp_path):
    """Facture jointe à la main à la 1re échéance ; la
    fenêtre disait « aucune opération trouvée »."""
    from comptesbudget.ui.dialogs_pieces import (
        COL_COCHE, COL_OPERATION, RapprocherFacturesDialog,
    )
    dates = ["2026-11-15", "2026-12-15", "2027-01-15", "2027-02-15"]
    db, vue = _vue(tmp_path, *[_tx(id=f"e{i}", date=d, montant=-50.00)
                               for i, d in enumerate(dates, 1)])
    dossier = tmp_path / "factures"
    dossier.mkdir()
    f = _pdf(dossier, "Amazon_2026-11-15_200,00EUR.pdf")
    db.ajouter_piece("e1", f)
    dlg = RapprocherFacturesDialog(None, db, dossier)
    assert dlg.table.item(0, COL_COCHE).checkState() == Qt.Checked
    assert "déjà jointe à 1 sur 4" in dlg.table.cellWidget(
        0, COL_OPERATION).currentText()
    dlg.joindre()
    for i in range(1, 5):
        assert len(db.pieces_de(f"e{i}")) == 1      # pas de doublon sur e1
    dlg.deleteLater()

    # Rouverte : tout est joint, la ligne le dit et ne propose plus rien.
    dlg = RapprocherFacturesDialog(None, db, dossier)
    combo = dlg.table.cellWidget(0, COL_OPERATION)
    assert combo.currentText().startswith("déjà jointe")
    assert not combo.isEnabled()
    assert "1 facture déjà jointe" in dlg.lbl_etat.text()
    assert "sans opération" not in dlg.lbl_etat.text()
    dlg.deleteLater()


def test_fenetre_achat_groupe(qapp, tmp_path):
    from comptesbudget.ui.dialogs_pieces import (
        COL_OPERATION, RapprocherFacturesDialog,
    )
    db, vue = _vue(tmp_path, _tx(id="g", date="2026-07-25", montant=-55.00))
    dossier = tmp_path / "factures"
    dossier.mkdir()
    _pdf(dossier, "Amazon_2026-07-25_35,00EUR.pdf", b"1")
    _pdf(dossier, "Amazon_2026-07-25_20,00EUR.pdf", b"2")
    dlg = RapprocherFacturesDialog(None, db, dossier)
    assert "payée avec 1 autre facture" in dlg.table.cellWidget(
        0, COL_OPERATION).currentText()
    dlg.joindre()
    assert sorted(p["nom"] for p in db.pieces_de("g")) == [
        "Amazon_2026-07-25_20,00EUR.pdf", "Amazon_2026-07-25_35,00EUR.pdf"]
    dlg.deleteLater()


def test_fenetre_de_rapprochement_dossier_vide(qapp, tmp_path):
    from comptesbudget.ui.dialogs_pieces import RapprocherFacturesDialog
    db, vue = _vue(tmp_path, _tx(id="a"))
    vide = tmp_path / "vide"
    vide.mkdir()
    dlg = RapprocherFacturesDialog(None, db, vide)
    assert dlg.table.rowCount() == 0
    assert "Aucune facture" in dlg.lbl_etat.text()
    assert not dlg.btn_ok.isEnabled()
    dlg.deleteLater()


def test_operation_ventilee_et_jointe_montre_les_deux(qapp, tmp_path):
    """Report des pièces jointes après la ventilation (01-12-2026) : sur la
    même ligne, le 📎 devant le libellé et la flèche des parts devant la
    catégorie ; le menu propose à la fois de ventiler et d'ouvrir la facture."""
    db, vue = _vue(tmp_path, _tx(id="a", montant=-10.00))
    db.enregistrer_parts("a", [
        {"categorie": "Alimentation", "sous_cat": "", "montant": -6.00},
        {"categorie": "Animaux", "sous_cat": "", "montant": -4.00}])
    db.ajouter_piece("a", _pdf(tmp_path))
    vue.reload_from_db()
    assert vue.model.item(0, 3).text() == "📎 AMAZON"
    assert vue.model.item(0, 4).text().startswith("▸ ")
    vue.table.selectRow(0)
    intitules = _intitules(vue)
    assert any("Ventiler" in t for t in intitules)
    assert any("Ouvrir" in t and "facture.pdf" in t for t in intitules)


# ── Recherche globale (🔍) ───────────────────────────────────────

def _libelles_recherche(dlg):
    # Colonnes : pointage, date, date de valeur, LIBELLÉ (la 4e, indice 3).
    return [dlg.model.item(r, 3).text() for r in range(dlg.model.rowCount())]


def test_la_recherche_montre_le_trombone_des_operations_jointes(qapp, tmp_path):
    """Comme dans l'onglet Opérations : 📎 devant le libellé d'une opération
    qui a une facture jointe, rien devant les autres."""
    from comptesbudget.ui.search import GlobalSearchDialog
    db, _vue_ops = _vue(tmp_path, _tx(id="a", libelle="AMAZON"),
                        _tx(id="b", libelle="BOULANGERIE",
                            libelle_op="BOULANGERIE", montant=-5.0))
    db.ajouter_piece("a", _pdf(tmp_path))
    dlg = GlobalSearchDialog(None, db)
    assert sorted(_libelles_recherche(dlg)) == ["BOULANGERIE", "📎 AMAZON"]
    # Le trombone ne gêne pas la recherche par libellé.
    dlg.edit.setText("amazon")
    assert _libelles_recherche(dlg) == ["📎 AMAZON"]


def test_la_recherche_met_le_trombone_a_jour_apres_modification(qapp, tmp_path,
                                                                 monkeypatch):
    """Après « Modifier… » depuis la Recherche, la liste est relue : une
    facture retirée entre-temps fait disparaître le 📎."""
    from comptesbudget.ui.search import GlobalSearchDialog
    db, _vue_ops = _vue(tmp_path, _tx(id="a", libelle="AMAZON"))
    pid = db.ajouter_piece("a", _pdf(tmp_path))
    dlg = GlobalSearchDialog(None, db)
    assert _libelles_recherche(dlg) == ["📎 AMAZON"]
    db.retirer_piece(pid)
    dlg._reindex()
    dlg._search()
    assert _libelles_recherche(dlg) == ["AMAZON"]
