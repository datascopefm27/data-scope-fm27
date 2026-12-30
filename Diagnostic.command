#!/bin/bash
# Diagnostic sur Mac. Dans le Terminal :  bash Diagnostic.command
cd "$(dirname "$0")" || exit 1
if [ ! -x .venv/bin/python ]; then echo "Lance d abord :  bash installer.command"; exit 1; fi
.venv/bin/python diagnostic.py "$@"
