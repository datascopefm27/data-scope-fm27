#!/bin/bash
# Tableau de bord sur Mac. Dans le Terminal :  bash Construire.command
cd "$(dirname "$0")" || exit 1
if [ ! -x .venv/bin/python ]; then echo "Lance d abord :  bash installer.command"; exit 1; fi
.venv/bin/python construire.py "$@" && open tableau.html
