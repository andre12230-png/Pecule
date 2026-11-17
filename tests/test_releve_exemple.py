"""Le relevé d'exemple proposé aux personnes qui veulent essayer Pécule
(docs/exemples/releve-exemple.csv) doit toujours s'importer sans réglage.

Il ne contient que des valeurs inventées. Si ce test casse, c'est que le
format d'import a changé : il faut alors réécrire le fichier d'exemple,
pas le laisser périmé."""
import os

from comptesbudget.csv_import import import_csv
from comptesbudget.database import Database

CHEMIN = os.path.join(os.path.dirname(__file__), "..", "docs", "exemples",
                      "releve-exemple.csv")


def test_releve_exemple_s_importe_en_entier(tmp_path):
    db = Database(str(tmp_path / "exemple.db"))
    res = import_csv(CHEMIN, db)
    assert res.importees == 60
    assert res.doublons == 0
    assert res.illisibles == 0
    # Un second import ne doit rien ajouter : tout est reconnu comme doublon.
    res2 = import_csv(CHEMIN, db)
    assert res2.importees == 0
    assert res2.doublons == 60
