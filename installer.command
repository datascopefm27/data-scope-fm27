#!/bin/bash
# Installation sur Mac. Dans le Terminal :  bash installer.command
cd "$(dirname "$0")" || exit 1
echo "Installation de l outil de lecture des sauvegardes (fmsave)..."
PY=""
for c in python3.14 python3.13 python3.12 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)"; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then echo "Python 3.12 ou plus recent est necessaire : https://www.python.org/downloads/macos/"; exit 1; fi
"$PY" -m venv .venv || { echo "Creation de l environnement impossible."; exit 1; }
.venv/bin/python -m pip install --quiet "fmsave==0.26.0" pillow || { echo "Installation impossible."; exit 1; }
echo "Termine. Lance maintenant :  bash Diagnostic.command"
