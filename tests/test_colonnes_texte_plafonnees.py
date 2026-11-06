"""Colonnes Catégorie, Sous-catégorie et Type plafonnées (06-11-2026).

Constat sous Linux puis mesuré sous Windows : dans la Recherche globale
(fenêtre de 1 000 px), une sous-catégorie longue prenait 439 px, le
Libellé tombait à 100 px (« Bo… ») et la colonne Crédit sortait de la
fenêtre : 1 515 px de colonnes pour 962 px visibles.

Ces trois colonnes prennent la largeur de leur contenu, mais pas plus
qu'un plafond ; un texte plus long est coupé par « … » et se lit en entier
au survol. Les dates et les montants, eux, ne sont jamais coupés.
Données inventées.
"""
from PySide6.QtCore import Qt

from comptesbudget.database import Database

CATEGORIES = [
    ("Logement - maison", "Électricité et gaz du logement principal"),
    ("Alimentation", "Supermarché et courses de la semaine entière"),
    ("Santé", "Remboursements de la mutuelle santé complémentaire"),
    ("Transports", "Recharges du véhicule électrique à la maison"),
]


def _base(tmp_path):
    db = Database(str(tmp_path / "t.db"))
    for i in range(20):
        cat, sous = CATEGORIES[i % 4]
        db.insert_tx({
            "id": f"t{i}", "date": f"2026-06-{i + 1:02d}", "date_valeur": "",
            "libelle": f"PAIEMENT CARTE COMMERCANT EXEMPLE {i}",
            "libelle_op": "", "reference": "",
            "type": "Prelevement" if i % 2 else "Carte bancaire",
            "categorie": cat, "sous_cat": sous, "info": "",
            "montant": -123.45 if i % 3 else 1500.0, "pointee": 1})
    return db


def test_recherche_globale_colonnes_de_texte_plafonnees(qapp, tmp_path):
    """Mesure sous Windows (vrai affichage, fenêtre de 1 000 px) : Libellé
    53 px avant, 120 px environ après ; Sous-catégorie 241 → 144 px ;
    « Logement - maison » lisible en entier. Le test, lui,
    tourne hors écran, où les polices sont plus larges : il vérifie donc le
    plafond et la place rendue au Libellé, pas des pixels fixes."""
    from PySide6.QtWidgets import QLineEdit
    from comptesbudget.ui.models import COLONNES_TEXTE, PLAFONDS_PAR_COLONNE
    from comptesbudget.ui.search import GlobalSearchDialog

    dlg = GlobalSearchDialog(None, _base(tmp_path))
    dlg.show()
    dlg.findChild(QLineEdit).setText("exemple")
    dlg._search()
    qapp.processEvents()
    table = dlg.table
    entete = table.horizontalHeader()
    caractere = table.fontMetrics().averageCharWidth()
    for col in COLONNES_TEXTE:
        assert entete.sectionSize(col) <= caractere * PLAFONDS_PAR_COLONNE[col], col
    # Fenêtre assez large pour les colonnes plafonnées et 250 px de Libellé :
    # tout tient, et le Libellé a bien la place restante.
    autres = sum(entete.sectionSize(c) for c in range(9) if c != 3)
    dlg.resize(autres + 250 + 80, dlg.height())
    qapp.processEvents()
    largeurs = [entete.sectionSize(c) for c in range(9)]
    assert sum(largeurs) <= table.viewport().width(), largeurs
    assert largeurs[3] >= 200, largeurs


def test_texte_coupe_se_lit_au_survol(qapp, tmp_path):
    from comptesbudget.ui.models import TxTableModel

    modele = TxTableModel()
    modele.load([dict(t) for t in _base(tmp_path).list_tx()])
    sous = modele.index(0, 5).data(Qt.ToolTipRole)
    cat = modele.index(0, 4).data(Qt.ToolTipRole)
    assert sous and sous == modele.index(0, 5).data(Qt.DisplayRole)
    assert cat and cat == modele.index(0, 4).data(Qt.DisplayRole)


def test_dates_et_montants_jamais_coupes(qapp, tmp_path):
    """Le plafond ne touche que le texte : dates et montants gardent la
    largeur de leur contenu."""
    from PySide6.QtWidgets import QHeaderView
    from comptesbudget.ui.views.operations import OperationsView

    vue = OperationsView(_base(tmp_path))
    entete = vue.table.horizontalHeader()
    for col in (0, 1, 2, 7, 8):
        assert entete.sectionResizeMode(col) == QHeaderView.ResizeToContents
    assert entete.sectionResizeMode(3) == QHeaderView.Stretch
