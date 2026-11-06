#!/usr/bin/env bash
# ==========================================================================
#  Construit l'AppImage de Pécule dans un Ubuntu 22.04 isolé (conteneur
#  Podman), pour qu'elle démarre sur le plus grand nombre de PC Linux.
#
#  Pourquoi : une AppImage ne démarre que sur les Linux dont la glibc est au
#  moins aussi récente que celle du PC qui l'a construite. Construite sur
#  Ubuntu 26.04, elle réclamait la glibc 2.43 (essai du 06/11/2026). Dans
#  Ubuntu 22.04, elle ne demande que la 2.35 : Ubuntu 22.04, Mint 21,
#  Debian 12, Fedora 36 et plus récents. Qt (PySide6) ne descend pas sous
#  la 2.34 de toute façon.
#
#  À lancer sur PC-LINUX :
#      bash outils/construire_linux_compatible.sh
#
#  Ce que fait le script :
#    1. copie le code dans ~/pecule-compat/projet (sans aucune base) ;
#    2. lance outils/construire_linux.sh tel quel dans le conteneur, avec
#       ~/pecule-compat comme dossier personnel : rien ne touche à
#       ~/pecule-linux ni à ~/.local/share/Pecule ;
#    3. dépose dans ~/pecule-compat/projet/dist-linux/ deux exemplaires :
#       Pecule-<version>-x86_64.AppImage et Pecule-x86_64.AppImage, le nom
#       fixe à joindre à la sortie GitHub (bouton Mise à jour, site, README).
#
#  Demande : podman (sudo apt install podman). Aucun mot de passe : le
#  conteneur tourne avec les droits de l'utilisateur.
# ==========================================================================
set -euo pipefail

PROJET="$(cd "$(dirname "$0")/.." && pwd)"
COMPAT="$HOME/pecule-compat"
IMAGE="docker.io/library/ubuntu:22.04"

echo "=== Copie du code dans $COMPAT/projet ==="
mkdir -p "$COMPAT/projet" "$HOME/.cache/pecule-outils"
rsync -a --delete \
    --exclude '.git/' --exclude 'build/' --exclude 'dist/' \
    --exclude 'dist-linux/' --exclude '__pycache__/' --exclude '.venv/' \
    --exclude '*.db' --exclude '*.db-*' --exclude 'sauvegardes/' \
    "$PROJET/" "$COMPAT/projet/"

echo "=== Construction dans $IMAGE ==="
# Dans le conteneur on est « root » (sans danger : c'est l'utilisateur
# vu de dehors). Le script attend sudo : on l'installe d'abord.
# appimagetool est partagé avec la construction habituelle (même cache).
# L'image Ubuntu est nue : on y ajoute les bibliothèques que Qt réclame et
# qu'un bureau Ubuntu a déjà (libglib… : essai du 06/11/2026).
# Python 3.12 vient du dépôt deadsnakes (Ubuntu 22.04 n'a que 3.10, avec
# laquelle PySide6 plante) : installé dans le conteneur seulement.
podman run --rm \
    -e HOME=/compat \
    -e DEBIAN_FRONTEND=noninteractive \
    -e LANG=C.UTF-8 \
    -e PYTHON=python3.12 \
    -v "$COMPAT:/compat" \
    -v "$HOME/.cache/pecule-outils:/compat/.cache/pecule-outils" \
    "$IMAGE" \
    bash -c 'apt-get update -qq && apt-get install -y -qq sudo \
                 libglib2.0-0 libx11-6 libx11-xcb1 libxext6 libxrender1 \
                 libxi6 libsm6 libice6 libfreetype6 libgssapi-krb5-2 \
                 libxkbcommon0 libwayland-client0 libwayland-cursor0 \
                 libwayland-egl1 libdrm2 libgbm1 software-properties-common \
                 >/dev/null \
             && add-apt-repository -y ppa:deadsnakes/ppa >/dev/null \
             && apt-get install -y -qq python3.12 python3.12-venv libpython3.12 >/dev/null \
             && bash /compat/projet/outils/construire_linux.sh'

echo
echo "AppImage compatible : $COMPAT/projet/dist-linux/"
ls -lh "$COMPAT/projet/dist-linux/"
