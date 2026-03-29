@echo off
setlocal

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Ambiente virtuale non trovato in .venv
    echo Crea prima l'ambiente virtuale e installa le dipendenze.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --windowed --name Meteo meteo.py

if errorlevel 1 (
    echo.
    echo Build non riuscita.
    pause
    exit /b 1
)

echo.
echo Eseguibile creato con successo in dist\Meteo.exe
pause