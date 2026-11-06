"""Le code doit rester lisible par Python 3.9, comme l'annonce le README.

Défaut trouvé le 06-11-2026 en construisant la version Linux dans un
Ubuntu 22.04 : une f-string réutilisait ses propres guillemets
(f"{accorde(n, "n'est", ...)}"), écriture permise seulement à partir de
Python 3.12. Sous Python 3.10, Pécule ne démarrait même pas
(SyntaxError).

Ce test demande à ruff (outil d'analyse déjà utilisé pour le projet) de
relire tout le code avec les règles de Python 3.9 : toute écriture trop
récente y apparaît comme une erreur de syntaxe.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent


def _ruff_disponible():
    try:
        import ruff  # noqa: F401
        return True
    except ImportError:
        return shutil.which("ruff") is not None


@pytest.mark.skipif(not _ruff_disponible(), reason="ruff n'est pas installé")
def test_le_code_se_lit_avec_python_3_9():
    resultat = subprocess.run(
        [sys.executable, "-m", "ruff", "check",
         "--target-version", "py39",
         "--select", "E9",          # erreurs de syntaxe seulement
         "--no-cache",
         "comptesbudget", "pecule.py"],
        cwd=RACINE, capture_output=True, text=True, encoding="utf-8",
    )
    assert resultat.returncode == 0, (
        "Écriture trop récente pour Python 3.9 :\n" + resultat.stdout
    )
