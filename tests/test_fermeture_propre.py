"""Fermeture de Pécule : la fenêtre principale est détruite par Pécule
lui-même, et non laissée au ménage de fin de PySide6.

Le 17-12-2026, Python s'arrêtait parfois en se fermant (« Fatal Python
error: Aborted », module ucrtbase.dll, code 0xc0000409), après la fermeture
de la fenêtre. Cause : une fenêtre secondaire ouverte par exec() passe sous
la propriété de Python tout en gardant la fenêtre principale pour parent.
Laissées au ménage de fin de PySide6, la fenêtre principale était parfois
détruite deux fois. Sur une sortie imitée de l'exe, environ 1 fois sur 20
quand des fenêtres secondaires avaient été ouvertes ; jamais quand la
fenêtre principale est détruite juste après app.exec().

Le plantage est trop rare pour un test fiable : ces tests vérifient la
condition qui le rend impossible (plus aucune fenêtre possédée par Python
quand Python se ferme)."""
import inspect

import shiboken6
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QDialog, QLineEdit, QWidget

from comptesbudget.database import Database

# Le vrai exec() de Qt, pris avant que conftest.py ne le remplace dans
# chaque test (il refuse les boîtes qui attendent un clic).
VRAI_EXEC = QDialog.exec


def _fenetre(tmp_path):
    from comptesbudget.ui.main_window import MainWindow
    db = Database(str(tmp_path / "fermeture.db"))
    db.set_setting("initial_balance", "0")
    return MainWindow(db)


def _fenetres_a_python(fenetre_principale_titre):
    """Les fenêtres encore possédées par Python qui appartiennent à la
    fenêtre de ce test (les autres tests en laissent d'autres)."""
    restes = []
    for o in shiboken6.getAllValidWrappers():
        if (isinstance(o, QWidget) and o is not QApplication.instance()
                and shiboken6.isValid(o) and shiboken6.ownedByPython(o)):
            principale = o.window().parentWidget() or o.window()
            if principale.window().windowTitle() == fenetre_principale_titre:
                restes.append(type(o).__name__)
    return restes


def test_exec_fait_passer_la_fenetre_secondaire_a_python(qapp, tmp_path,
                                                          monkeypatch):
    """Ce que fait PySide6 et qui rend la destruction de fin risquée : après
    un vrai exec(), la fenêtre secondaire est « possédée par Python » alors
    qu'elle a la fenêtre principale pour parent. Si PySide6 change un jour
    ce comportement, ce test le dira."""
    monkeypatch.setattr(QDialog, "exec", VRAI_EXEC)
    w = _fenetre(tmp_path)
    secondaire = QDialog(w)
    assert not shiboken6.ownedByPython(secondaire)
    QTimer.singleShot(0, secondaire.reject)
    secondaire.exec()
    assert shiboken6.ownedByPython(secondaire)
    assert secondaire.parent() is w


def test_fermer_proprement_detruit_la_fenetre_et_ses_filles(qapp, tmp_path,
                                                            monkeypatch):
    from comptesbudget.app import fermer_proprement
    monkeypatch.setattr(QDialog, "exec", VRAI_EXEC)
    w = _fenetre(tmp_path)
    w.setWindowTitle("Essai de fermeture propre")
    secondaire = QDialog(w)
    QLineEdit(secondaire)
    QTimer.singleShot(0, secondaire.reject)
    secondaire.exec()
    w.show()
    w.close()

    fermer_proprement(w)

    assert not shiboken6.isValid(w)
    assert not shiboken6.isValid(secondaire)
    assert _fenetres_a_python("Essai de fermeture propre") == []


def test_main_ferme_proprement_apres_la_boucle_de_l_appli():
    """main() détruit la fenêtre après app.exec(), avant sys.exit : c'est à
    cet endroit que le ménage de fin de PySide6 commençait."""
    from comptesbudget import app as module_app
    source = inspect.getsource(module_app.main)
    assert "sys.exit(app.exec())" not in source
    assert "fermer_proprement(w)" in source
    assert (source.index("app.exec()") < source.index("fermer_proprement(w)")
            < source.rindex("sys.exit("))
