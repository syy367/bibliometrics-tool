@echo off
rem One-click dependency installer for new machines.
rem Requires Python 3.10+ installed and available in PATH.
rem Double-click this file once, then use 启动软件.bat to run.
cd /d "%~dp0"

echo [1/3] Creating virtual environment (.venv) ...
python -m venv .venv
if errorlevel 1 (
    echo ERROR: Python not found in PATH.
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    echo and tick "Add python.exe to PATH" during install.
    pause
    exit /b 1
)

echo [2/3] Upgrading pip ...
".venv\Scripts\python.exe" -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo ERROR: pip upgrade failed. Check network connection.
    pause
    exit /b 1
)

echo [3/3] Installing dependencies ...
".venv\Scripts\python.exe" -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo ERROR: dependency installation failed. Check network connection.
    pause
    exit /b 1
)

echo.
echo Install finished! Now double-click "启动软件.bat" to run.
pause
