@echo off
chcp 65001 >nul
"%~dp0.venv\Scripts\python.exe" "%~dp0construire.py" %*
if errorlevel 1 (pause & exit /b 1)
start "" "%~dp0tableau.html"
