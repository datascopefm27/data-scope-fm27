@echo off
chcp 65001 >nul
echo Installation de l outil de lecture des sauvegardes (fmsave)...
python -m venv "%~dp0.venv" || (echo Python 3.12 ou plus recent est necessaire : https://www.python.org/downloads/ & pause & exit /b 1)
"%~dp0.venv\Scripts\python.exe" -m pip install --quiet fmsave==0.26.0 pillow || (echo Installation impossible. & pause & exit /b 1)
echo Termine. Lance maintenant Diagnostic.cmd
pause
