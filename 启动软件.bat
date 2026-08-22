@echo off
rem One-click launcher for the bibliometrics software.
rem Double-click this file; browser will open automatically.
rem Close the black window to stop the app.
cd /d "%~dp0"
".venv\Scripts\python.exe" -m streamlit run src\bibliometrics\main.py
pause
