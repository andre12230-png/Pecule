"""Bilan, essai de design moderne : les quatre tuiles du haut alignées.

Signalé par l'auteur le 11-12-2026, sur l'exe d'essai : la tuile « Solde
bancaire réel » a une explication de quatre lignes ; la rangée prend sa
hauteur, et dans les trois autres tuiles le titre et le montant
descendaient (la place en trop était partagée entre les textes, chacun
centré dans sa part). Test écrit avant la correction et vu en échec.
"""
from PySide6.QtCore import Qt

from comptesbudget.database import Database


def test_titres_et_montants_des_tuiles_a_la_meme_hauteur(qapp, tmp_path):
    from comptesbudget.ui.views.bilan import BilanView
    db = Database(str(tmp_path / "tuiles.db"))
    db.set_setting("initial_balance", "1000")
    db.set_setting("initial_date", "2020-01-01")
    vue = BilanView(db)
    vue.setAttribute(Qt.WA_DontShowOnScreen, True)
    vue.resize(1060, 900)
    vue.show()
    tuiles = list(vue.kpis.values())
    assert len(tuiles) == 4
    # Une explication longue dans la première tuile, courte ailleurs.
    tuiles[0]._sub.setText("Une explication longue " * 12)
    for t in tuiles[1:]:
        t._sub.setText("Courte")
    for _ in range(5):
        qapp.processEvents()

    def haut_du_texte(etiquette, tuile):
        """Position verticale de la première ligne de texte dans la tuile
        (le texte d'un QLabel peut être centré dans un cadre plus haut)."""
        cadre = etiquette.contentsRect()
        haut_texte = etiquette.heightForWidth(cadre.width())
        if haut_texte < 0:
            haut_texte = etiquette.sizeHint().height()
        decalage = 0
        if etiquette.alignment() & Qt.AlignVCenter:
            decalage = (cadre.height() - haut_texte) // 2
        return etiquette.mapTo(tuile, cadre.topLeft()).y() + max(decalage, 0)

    titres = {haut_du_texte(t._label, t) for t in tuiles}
    montants = {haut_du_texte(t._value, t) for t in tuiles}
    assert len(titres) == 1, f"titres à des hauteurs différentes : {titres}"
    assert len(montants) == 1, f"montants à des hauteurs différentes : {montants}"
    vue.deleteLater()


def test_titres_reviennent_sur_une_ligne_quand_la_fenetre_s_elargit(qapp, tmp_path):
    """Vu dans l'exe d'essai : la hauteur commune des titres, prise en
    fenêtre étroite (deux lignes), restait bloquée une fois la fenêtre
    agrandie ; un grand blanc séparait alors titre et montant."""
    from comptesbudget.ui.views.bilan import BilanView
    db = Database(str(tmp_path / "elargie.db"))
    vue = BilanView(db)
    vue.setAttribute(Qt.WA_DontShowOnScreen, True)
    titre = next(iter(vue.kpis.values()))._label
    hauteur_ligne = titre.fontMetrics().lineSpacing()
    vue.resize(500, 900)
    vue.show()
    for _ in range(5):
        qapp.processEvents()
    assert titre.height() > 1.5 * hauteur_ligne, "le titre devrait tenir sur deux lignes"
    vue.resize(4000, 900)
    for _ in range(5):
        qapp.processEvents()
    for t in (c._label for c in vue.kpis.values()):
        assert t.height() < 1.5 * hauteur_ligne, f"titre resté haut : {t.height()} px"
    vue.deleteLater()
