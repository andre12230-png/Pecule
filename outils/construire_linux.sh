#!/usr/bin/env bash
# ==========================================================================
#  Construit la version Linux de Pécule : un fichier AppImage.
#
#  Consigne de l'auteur (06-11-2026) : tout ce qui touche à Linux se fait sur
#  PC-LINUX. ATTENTION : ce script construit avec le Linux de la machine ;
#  l'AppImage obtenue ne se lance que sur un Linux aussi récent qu'elle.
#  C'est la construction de tous les jours, pour PC-LINUX lui-même.
#  La version PUBLIQUE se construit avec construire_linux_compatible.sh
#  (conteneur Ubuntu 22.04), pour viser le plus de Linux possible :
#  Ubuntu 22.04, Mint 21, Debian 12, Fedora 36 et plus récents.
#
#  À lancer sur PC-LINUX, depuis le dossier du code de Pécule :
#      bash outils/construire_linux.sh
#
#  Ce que fait le script, dans l'ordre :
#    1. installe les paquets Ubuntu dont Qt a besoin (demande le mot de
#       passe d'Ubuntu, une seule fois) ;
#    2. copie le code dans un dossier de travail (~/pecule-linux), sans
#       les bases ni les constructions Windows ;
#    3. crée un environnement Python à part et y installe PySide6,
#       PyInstaller et pytest ;
#    4. lance tous les tests : s'il y en a un qui échoue, on s'arrête ;
#    5. construit le programme avec PyInstaller (même réglage que
#       Construire-Exe.bat : un dossier autonome, sans console) ;
#    6. l'emballe en un seul fichier AppImage avec appimagetool
#       (téléchargé une fois depuis le dépôt officiel AppImage sur GitHub) ;
#    7. recopie le résultat dans dist-linux/, à côté du code, en deux
#       exemplaires : Pecule-<version>-x86_64.AppImage (pour savoir quelle
#       version c'est) et Pecule-x86_64.AppImage, le nom FIXE à joindre à la
#       sortie sur GitHub (c'est celui du bouton Mise à jour et du site).
#
#  Rien ne touche aux données : la version Linux range les siennes dans
#  ~/.local/share/Pecule ; le script n'y touche pas.
# ==========================================================================
set -euo pipefail

# Dossier du code de Pécule (le script est dans outils/).
PROJET="$(cd "$(dirname "$0")/.." && pwd)"
TRAVAIL="$HOME/pecule-linux"
OUTILS="$HOME/.cache/pecule-outils"
SORTIE="$PROJET/dist-linux"

# Numéro de version lu dans le code : une seule source, constants.py.
VERSION="$(grep -m1 '^APP_VERSION' "$PROJET/comptesbudget/constants.py" \
           | sed -E 's/.*"([^"]+)".*/\1/')"
echo "=== Pécule $VERSION pour Linux ==="

echo
echo "=== 1/7 : Paquets Ubuntu ==="
# python3-venv : environnement Python à part.  Les bibliothèques lib* sont
# celles que Qt réclame pour ouvrir une fenêtre.  fonts-noto-color-emoji :
# les pictogrammes du menu (💾, 🔄, 💬).  file : utilisé par appimagetool.
sudo apt-get update -qq
sudo apt-get install -y -qq \
    python3-venv python3-pip rsync file wget \
    libegl1 libgl1 libxkbcommon-x11-0 libxcb-cursor0 libxcb-icccm4 \
    libxcb-keysyms1 libxcb-shape0 libxcb-xinerama0 libxcb-randr0 \
    libxcb-render-util0 libxcb-image0 libfontconfig1 libdbus-1-3 \
    fonts-noto-color-emoji

echo
echo "=== 2/7 : Copie du code dans $TRAVAIL ==="
# Ni l'historique git, ni les constructions Windows, ni aucune base de
# comptes : seulement le code et ce qui est livré avec lui.
mkdir -p "$TRAVAIL"
rsync -a --delete \
    --exclude '.git/' --exclude 'build/' --exclude 'dist/' \
    --exclude 'dist-linux/' --exclude '__pycache__/' --exclude '.venv/' \
    --exclude '*.db' --exclude '*.db-*' --exclude 'sauvegardes/' \
    "$PROJET/" "$TRAVAIL/src/"

echo
echo "=== 3/7 : Environnement Python ==="
# PYTHON choisit l'interpréteur (python3 par défaut). Il faut Python 3.12
# ou plus : avec 3.10, PySide6 6.12 plante en remplissant un long tableau
# (« deallocating None », Recherche globale à 501 lignes, essai du
# 06/11/2026). Si l'environnement existant n'a pas la bonne version, on le
# refait.
PYTHON="${PYTHON:-python3}"
VOULU="$("$PYTHON" -c 'import sys; print(sys.version.split()[0])')"
if [ -x "$TRAVAIL/venv/bin/python" ] &&    [ "$("$TRAVAIL/venv/bin/python" -c 'import sys; print(sys.version.split()[0])')" != "$VOULU" ]; then
    rm -rf "$TRAVAIL/venv"
fi
if [ ! -d "$TRAVAIL/venv" ]; then
    "$PYTHON" -m venv "$TRAVAIL/venv"
fi
PY="$TRAVAIL/venv/bin/python"
"$PY" -m pip install --quiet --upgrade pip
"$PY" -m pip install --quiet -r "$TRAVAIL/src/requirements-dev.txt"
"$PY" -c "import PySide6, PyInstaller, sys; print('Python      :', sys.version.split()[0]); print('PySide6     :', PySide6.__version__); print('PyInstaller :', PyInstaller.__version__)"

echo
echo "=== 4/7 : Tests ==="
# QT_QPA_PLATFORM=offscreen : les tests d'écran tournent sans ouvrir de
# fenêtre.
( cd "$TRAVAIL/src" && QT_QPA_PLATFORM=offscreen "$PY" -m pytest -q )

echo
echo "=== 5/7 : Construction du programme ==="
cd "$TRAVAIL"
rm -rf build dist
# Sous Linux, --add-data sépare la source et la destination par « : »
# (et non « ; » comme sous Windows). Chemin complet obligatoire : avec
# --specpath, PyInstaller lit les chemins courts à partir de build/ (erreur
# « Unable to find …/build/src/Budget.ico », essai du 29/10/2026).
"$PY" -m PyInstaller \
    --noconfirm \
    --onedir \
    --windowed \
    --name "Pecule" \
    --add-data "$TRAVAIL/src/Budget.ico:." \
    --add-data "$TRAVAIL/src/auteur.png:." \
    --add-data "$TRAVAIL/src/icones:icones" \
    --collect-data spellchecker \
    --distpath "$TRAVAIL/dist" \
    --workpath "$TRAVAIL/build" \
    --specpath "$TRAVAIL/build" \
    "src/pecule.py"
if [ ! -x "$TRAVAIL/dist/Pecule/Pecule" ]; then
    echo "ERREUR : le programme n'a pas été produit."
    exit 1
fi
# L'appli cherche son icône et le portrait de la fenêtre « À propos de
# l'auteur » à côté du programme (_app_dir) : on les y met. Mêmes fichiers
# que Construire-Exe.bat (test_linux_embarque_les_memes_fichiers_que_windows).
cp "$TRAVAIL/src/Budget.ico" "$TRAVAIL/dist/Pecule/Budget.ico"
cp "$TRAVAIL/src/auteur.png" "$TRAVAIL/dist/Pecule/auteur.png"

echo
echo "=== 6/7 : Emballage en AppImage ==="
APPDIR="$TRAVAIL/Pecule.AppDir"
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/lib"
cp -a "$TRAVAIL/dist/Pecule" "$APPDIR/usr/lib/Pecule"

# Icône en PNG (une AppImage n'accepte pas le .ico), tirée de Budget.ico
# par Qt lui-même.
QT_QPA_PLATFORM=offscreen "$PY" - "$TRAVAIL/src/Budget.ico" "$APPDIR/pecule.png" <<'FIN_PY'
import sys
from PySide6.QtGui import QGuiApplication, QIcon
app = QGuiApplication([])
pixmap = QIcon(sys.argv[1]).pixmap(256, 256)
if pixmap.isNull() or not pixmap.save(sys.argv[2], "PNG"):
    sys.exit("ERREUR : icône PNG impossible à produire.")
FIN_PY

# Fiche qui présente l'appli au bureau Linux (menu, nom, icône).
cat > "$APPDIR/pecule.desktop" <<FIN_DESKTOP
[Desktop Entry]
Type=Application
Name=Pécule
Comment=Comptes et budget personnels, 100 % hors ligne
Exec=Pecule
Icon=pecule
Categories=Office;Finance;
Terminal=false
X-AppImage-Version=$VERSION
FIN_DESKTOP

# Point d'entrée de l'AppImage : lance le programme construit.
cat > "$APPDIR/AppRun" <<'FIN_APPRUN'
#!/bin/sh
ICI="$(dirname "$(readlink -f "$0")")"
exec "$ICI/usr/lib/Pecule/Pecule" "$@"
FIN_APPRUN
chmod +x "$APPDIR/AppRun"

# appimagetool : l'outil officiel qui fabrique le fichier AppImage.
mkdir -p "$OUTILS"
OUTIL="$OUTILS/appimagetool-x86_64.AppImage"
if [ ! -x "$OUTIL" ]; then
    wget -q -O "$OUTIL" \
        "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage"
    chmod +x "$OUTIL"
fi
# --appimage-extract-and-run : l'outil se lance même sans FUSE installé.
ARCH=x86_64 "$OUTIL" --appimage-extract-and-run --no-appstream \
    "$APPDIR" "$TRAVAIL/Pecule-x86_64.AppImage"

echo
echo "=== 7/7 : Recopie dans dist-linux ==="
mkdir -p "$SORTIE"
cp "$TRAVAIL/Pecule-x86_64.AppImage" "$SORTIE/Pecule-$VERSION-x86_64.AppImage"
# Nom fixe, celui que la sortie GitHub doit porter (voir APPIMAGE_URL).
cp "$TRAVAIL/Pecule-x86_64.AppImage" "$SORTIE/Pecule-x86_64.AppImage"
ls -lh "$SORTIE/Pecule-$VERSION-x86_64.AppImage" "$SORTIE/Pecule-x86_64.AppImage"

echo
echo "=========================================================================="
echo " Terminé."
echo "   Fichier : $SORTIE/Pecule-$VERSION-x86_64.AppImage"
echo "   À joindre à la sortie : $SORTIE/Pecule-x86_64.AppImage"
echo "   Pour l'essayer :"
echo "     \"$SORTIE/Pecule-x86_64.AppImage\""
echo "=========================================================================="
