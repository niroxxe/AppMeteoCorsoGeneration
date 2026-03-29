import getpass
import os

import requests


API_URL = "https://api.weatherapi.com/v1/current.json"
REQUEST_TIMEOUT = 10
API_KEY_ENV_VAR = "WEATHERAPI_KEY"
HTTP_ERROR_MESSAGE = "Il servizio meteo ha restituito un errore HTTP."
NETWORK_ERROR_MESSAGE = "Errore di rete imprevisto durante la richiesta al servizio meteo."


def build_weather_summary(weather_data):
    """Estrae i dati principali del meteo in un formato pronto da mostrare."""
    location = weather_data["location"]
    current = weather_data["current"]

    return {
        "place": f"{location['name']}, {location['country']}",
        "condition": current["condition"]["text"],
        "temp_c": current["temp_c"],
        "temp_f": current["temp_f"],
    }


def format_weather_summary(weather_data):
    """Costruisce una stringa leggibile a partire dai dati meteo validati."""
    summary = build_weather_summary(weather_data)
    return (
        f"Meteo attuale per {summary['place']}:\n"
        f"Condizione: {summary['condition']}\n"
        f"Temperatura: {summary['temp_c']} °C\n"
        f"Temperatura: {summary['temp_f']} °F"
    )


def get_weather(api_key, city):
    """Recupera i dati meteo attuali da WeatherAPI per la citta richiesta.

    Args:
        api_key: Chiave API di WeatherAPI usata per autenticare la richiesta.
        city: Nome della citta per cui recuperare i dati meteo correnti.

    Returns:
        dict: Dizionario con la risposta JSON di WeatherAPI. In caso di
        successo contiene almeno le sezioni `location` e `current`.

    Raises:
        ValueError: Se `api_key` o `city` sono vuoti, se la risposta non e
        un JSON valido oppure se non contiene i campi attesi.
        requests.exceptions.RequestException: Se si verifica un errore di rete,
        timeout o una risposta HTTP non valida.
    """
    if not api_key or not api_key.strip():
        raise ValueError("API key mancante o non valida.")

    if not city or not city.strip():
        raise ValueError("Nome della citta mancante o non valido.")

    # Inviamo una richiesta GET all'endpoint di WeatherAPI.
    response = requests.get(
        API_URL,
        params={"key": api_key, "q": city, "aqi": "no"},
        timeout=REQUEST_TIMEOUT,
    )

    # Genera un'eccezione se il server risponde con errore HTTP.
    response.raise_for_status()

    try:
        data = response.json()
    except ValueError as error:
        raise ValueError("La risposta del servizio meteo non e in formato JSON valido.") from error

    if not isinstance(data, dict):
        raise ValueError("La risposta del servizio meteo ha un formato non valido.")

    # WeatherAPI puo restituire un errore anche in formato JSON.
    if "error" in data:
        raise ValueError(data["error"].get("message", "Errore sconosciuto dell'API."))

    if not isinstance(data.get("location"), dict) or not isinstance(data.get("current"), dict):
        raise ValueError("La risposta del servizio meteo non contiene i dati principali attesi.")

    condition = data["current"].get("condition")
    if not isinstance(condition, dict) or "text" not in condition:
        raise ValueError("La risposta del servizio meteo non contiene la descrizione del meteo.")

    return data


def get_api_key_from_environment():
    """Recupera la chiave API dalla variabile d'ambiente dedicata."""
    api_key = os.getenv(API_KEY_ENV_VAR, "").strip()
    return api_key or None


def prompt_api_key():
    """Richiede la chiave API senza mostrarla sul terminale."""
    try:
        return getpass.getpass("Inserisci la tua API key di WeatherAPI: ").strip()
    except (EOFError, KeyboardInterrupt):
        return ""


def main_cli():
    # Usiamo prima una variabile d'ambiente, poi un prompt non visibile.
    api_key = get_api_key_from_environment() or prompt_api_key()
    if not api_key:
        print(
            f"Errore: devi inserire una API key valida o configurare la variabile d'ambiente {API_KEY_ENV_VAR}."
        )
        return

    city = input("Inserisci il nome di una citta: ").strip()
    if not city:
        print("Errore: il nome della citta non puo essere vuoto.")
        return

    try:
        weather_data = get_weather(api_key, city)
    except requests.exceptions.Timeout:
        print("Errore di rete: la richiesta ha impiegato troppo tempo.")
        return
    except requests.exceptions.ConnectionError:
        print("Errore di rete: impossibile connettersi a Internet o al server.")
        return
    except requests.exceptions.HTTPError:
        print(HTTP_ERROR_MESSAGE)
        return
    except requests.exceptions.RequestException:
        print(NETWORK_ERROR_MESSAGE)
        return
    except ValueError as error:
        print(f"Errore nei dati inseriti o nella risposta API: {error}")
        return

    # Stampiamo un riepilogo semplice e leggibile.
    print()
    print(format_weather_summary(weather_data))


def main():
    from gui_meteo import run_app

    run_app()


if __name__ == "__main__":
    main()