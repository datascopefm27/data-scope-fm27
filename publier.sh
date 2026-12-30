#!/bin/bash
# Met le site en ligne : copie site/index.html et l'image d'aperçu dans le dépôt datascopefm27.github.io (GitHub Pages).
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"; T="$(mktemp -d)"
cp "$ICI/site/index.html" "$ICI/site/apercu.jpg" "$T/"; touch "$T/.nojekyll"; cd "$T"
git init -q -b main; git add -A
git -c user.name="Data Scope FM27" -c user.email="datascopefm27@users.noreply.github.com" commit -q -m "Site Data Scope FM27"
git push -q -f https://github.com/datascopefm27/datascopefm27.github.io.git main
echo "En ligne sous une minute : https://datascopefm27.github.io/"
