"""La fabrication par GitHub suit celle du PC, et ne part jamais toute seule.

outils/fabriquer_github.py recopie les options de Construire-Exe.bat : une
option ajoutée d'un seul côté donnerait deux programmes différents."""
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]


def _lire(*morceaux):
    return RACINE.joinpath(*morceaux).read_text(encoding="utf-8")


def _options_du_bat():
    """Options qui changent le contenu du programme, lues dans le .bat."""
    texte = _lire("Construire-Exe.bat")
    commande = texte[texte.index("-m PyInstaller ^"):texte.index("pecule.py")]
    ajouts = {a.replace("%~dp0", "") for a in
              re.findall(r'--add-data "([^"]+)"', commande)}
    autres = set(re.findall(r"--(?:hidden-import|collect-\w+) \S+", commande))
    return ajouts, autres


def _options_de_github():
    """Les mêmes, lues dans la recette de GitHub."""
    texte = _lire("outils", "fabriquer_github.py")
    ajouts = {a + b for a, b in re.findall(
        r'"--add-data", chemin\("([^"]+)"\) \+ "([^"]+)"', texte)}
    autres = {f"{a} {b}" for a, b in re.findall(
        r'"(--(?:hidden-import|collect-\w+))", "([^"]+)"', texte)}
    return ajouts, autres


def test_memes_options_que_sur_le_pc():
    ajouts, _ = _options_du_bat()
    assert "Budget.ico;." in ajouts, "le .bat n'est plus lu comme prévu"
    assert _options_de_github() == _options_du_bat()


def test_la_fabrication_se_lance_a_la_main_seulement():
    recette = _lire(".github", "workflows", "fabrication.yml")
    declencheurs = recette.split("\non:\n")[1].split("\n\n")[0]
    assert declencheurs.split() == ["workflow_dispatch:"]


def test_la_fabrication_ne_peut_rien_modifier():
    recette = _lire(".github", "workflows", "fabrication.yml")
    assert "permissions:\n  contents: read\n" in recette
    assert "secrets." not in recette
    assert ": write" not in recette


def test_les_versions_des_outils_sont_exactes():
    lignes = [x for x in _lire("outils", "versions-fabrication.txt").splitlines()
              if x and not x.startswith("#")]
    assert lignes and all("==" in x for x in lignes)


def test_le_demarreur_compile_vient_de_la_meme_version():
    """Variantes A et B : seul le démarreur doit différer."""
    def version(nom):
        return re.search(r"^pyinstaller==(\S+)", _lire("outils", nom), re.M)[1]
    assert version("versions-demarreur.txt") == version("versions-fabrication.txt")
    assert "--hash=sha256:" in _lire("outils", "versions-demarreur.txt")
