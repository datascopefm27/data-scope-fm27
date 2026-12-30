#!/bin/bash
# Mac : telecharge l'outil dans ~/data-scope-fm27, l'installe et lance le diagnostic.
# Rien n'est modifie dans Football Manager : la sauvegarde est copiee, seule la copie est lue.
set -e
D="$HOME/data-scope-fm27"
echo "Telechargement dans $D ..."
mkdir -p "$D"; cd "$D"
curl -fsSL "https://github.com/datascopefm27/data-scope-fm27/archive/refs/heads/main.zip" -o main.zip
unzip -oq main.zip; cp -R "data-scope-fm27-main/." .; rm -rf "data-scope-fm27-main" main.zip
bash installer.command
bash Construire.command "$@"
echo "Tableau de bord : $D/tableau.html"
