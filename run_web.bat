@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Please install Python first.
    pause
    exit /b 1
)

if not exist "model\model.json" (
    echo Model file was not found. The program will train or rebuild it first.
)

netstat -ano | findstr ":5000" | findstr "LISTENING" >nul
if not errorlevel 1 (
    echo Web server is already running. Opening browser...
    start "" "http://127.0.0.1:5000"
    exit /b 0
)

python -c "import flask, jieba, pypinyin" >nul 2>nul
if errorlevel 1 (
    echo Installing required Python packages...
    python -m pip install -r requirements.txt
)

powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 2; Start-Process 'http://127.0.0.1:5000'"
python web_app.py

pause
