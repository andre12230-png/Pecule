"""Fabrique Pécule sans poser de question (pour les machines de GitHub).

Reprend les étapes 2 et 3 de Construire-Exe.bat, avec les mêmes options de
PyInstaller (un test le vérifie : tests/test_fabrication_github.py). Ne touche à aucune installation : le résultat reste dans dist/.

Lancement :  py outils/fabriquer_github.py
"""
import hashlib
import os
import subprocess
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def chemin(*morceaux):
    """Chemin complet d'un fichier du projet (PyInstaller les veut complets)."""
    return os.path.join(RACINE, *morceaux)


def environnement_propre():
    """Variables d'environnement avec un PATH réduit à Python et à Windows.

    Les machines de GitHub portent beaucoup d'autres outils. PyInstaller
    prenait chez eux des bibliothèques de Windows et d'OpenSSL (45 fichiers
    au premier essai, 01-01-2027), inutiles et capables de gêner Qt."""
    python = os.path.dirname(sys.executable)
    windows = os.environ["SystemRoot"]
    propre = dict(os.environ)
    propre["PATH"] = os.pathsep.join(
        [python, os.path.join(python, "Scripts"),
         os.path.join(windows, "System32"), windows])
    return propre


def lancer(*commande):
    """Lance une commande Python et s'arrête au premier échec."""
    print(">", " ".join(commande), flush=True)
    subprocess.run([sys.executable, *commande], cwd=RACINE, check=True,
                   env=environnement_propre())


def verifier_bibliotheques(dossier):
    """S'arrête si une bibliothèque d'un autre outil a été prise."""
    etrangeres = sorted(
        nom for nom in os.listdir(dossier)
        if nom.lower() == "ucrtbase.dll"
        or nom.lower().startswith("api-ms-win-")
        or nom.lower().endswith("-x64.dll"))
    if etrangeres:
        raise SystemExit("ARRÊT : bibliothèques étrangères dans le programme :"
                         "\n  " + "\n  ".join(etrangeres))


def main():
    lancer(chemin("outils", "version_exe.py"),
           chemin("build", "version-exe.txt"))
    lancer("-m", "PyInstaller", "--noconfirm", "--onedir", "--windowed",
           "--name", "Pecule",
           "--icon", chemin("Budget.ico"),
           "--version-file", chemin("build", "version-exe.txt"),
           "--add-data", chemin("Budget.ico") + ";.",
           "--add-data", chemin("auteur.png") + ";.",
           "--add-data", chemin("icones") + ";icones",
           "--collect-data", "spellchecker",
           "--distpath", chemin("dist"),
           "--workpath", chemin("build"),
           "--specpath", chemin("build"),
           "pecule.py")
    exe = chemin("dist", "Pecule", "Pecule.exe")
    if not os.path.isfile(exe):
        raise SystemExit("ARRÊT : Pecule.exe n'a pas été produit.")
    verifier_bibliotheques(chemin("dist", "Pecule", "_internal"))
    with open(exe, "rb") as f:
        print("Pecule.exe SHA-256 :", hashlib.sha256(f.read()).hexdigest())


if __name__ == "__main__":
    main()
