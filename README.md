# Progetto Meteo

Applicazione Python che recupera il meteo corrente tramite WeatherAPI.

Il progetto offre due modalita di utilizzo:

- interfaccia grafica con Tkinter
- interfaccia testuale da terminale

## Requisiti

- Python 3.10 o superiore
- una API key valida di WeatherAPI

## Installazione

Apri un terminale nella cartella del progetto:

```powershell
cd "C:\Users\User\Desktop\corso IA"
```

Crea e attiva un ambiente virtuale:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Installa le dipendenze:

```powershell
pip install -r requirements.txt
```

Per creare l'eseguibile Windows installa anche PyInstaller:

```powershell
pip install pyinstaller
```

## Configurazione API key

Puoi impostare la chiave API come variabile d'ambiente:

```powershell
$env:WEATHERAPI_KEY="LA_TUA_API_KEY"
```

In alternativa, se non e impostata, il programma la richiede all'avvio.

## Avvio dell'applicazione grafica

Per avviare la GUI:

```powershell
py meteo.py
```

Questa modalita apre una finestra dove puoi inserire API key e citta.

## Avvio della versione da terminale

Per usare la versione CLI:

```powershell
py -c "import meteo; meteo.main_cli()"
```

La modalita CLI chiede la citta da cercare e stampa il riepilogo meteo nel terminale.

## Esecuzione dei test

Per eseguire i test automatici:

```powershell
py -m unittest test_meteo.py
```

## Creazione dell'eseguibile Windows

Per generare un file eseguibile `.exe` della GUI puoi usare lo script incluso nel progetto:

- fai doppio clic su `build_exe.bat`

In alternativa, da terminale:

```powershell
py -m PyInstaller --noconfirm --clean --onefile --windowed --name Meteo meteo.py
```

Al termine della build trovi l'applicazione qui:

```text
dist\Meteo.exe
```

L'eseguibile puo essere aperto con doppio clic, senza usare la riga di comando.

Note sulla build:

- viene generata la versione grafica, senza finestra console
- la cartella `build` e il file nella cartella `dist` vengono rigenerati a ogni build
- l'app continua a richiedere una API key valida di WeatherAPI

## File principali

- `meteo.py`: logica applicativa, accesso API, CLI e punto di ingresso principale
- `gui_meteo.py`: interfaccia grafica Tkinter
- `test_meteo.py`: test automatici
- `build_exe.bat`: script Windows per creare l'eseguibile
- `requirements.txt`: dipendenze Python

## Note

- Il punto di ingresso predefinito e l'interfaccia grafica.
- Se PowerShell blocca l'attivazione dell'ambiente virtuale, puoi eseguire temporaneamente:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```