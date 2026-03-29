import io
import os
import unittest
from unittest.mock import Mock, patch

import requests

import meteo


class TestGetWeather(unittest.TestCase):
    def test_get_weather_returns_data_when_api_response_is_valid(self):
        mock_response = Mock()
        mock_response.json.return_value = {
            "location": {"name": "Rome", "country": "Italy"},
            "current": {
                "temp_c": 22.0,
                "temp_f": 71.6,
                "condition": {"text": "Sunny"},
            },
        }

        with patch("meteo.requests.get", return_value=mock_response) as mock_get:
            result = meteo.get_weather("demo-key", "Rome")

        mock_get.assert_called_once_with(
            meteo.API_URL,
            params={"key": "demo-key", "q": "Rome", "aqi": "no"},
            timeout=meteo.REQUEST_TIMEOUT,
        )
        mock_response.raise_for_status.assert_called_once()
        self.assertEqual(result["location"]["name"], "Rome")
        self.assertEqual(result["current"]["temp_c"], 22.0)

    def test_get_weather_raises_value_error_when_api_returns_error_message(self):
        mock_response = Mock()
        mock_response.json.return_value = {
            "error": {"message": "No matching location found."}
        }

        with patch("meteo.requests.get", return_value=mock_response):
            with self.assertRaises(ValueError) as context:
                meteo.get_weather("demo-key", "Unknown City")

        self.assertEqual(str(context.exception), "No matching location found.")

    def test_get_weather_raises_value_error_when_city_is_blank(self):
        with self.assertRaises(ValueError) as context:
            meteo.get_weather("demo-key", "   ")

        self.assertEqual(str(context.exception), "Nome della citta mancante o non valido.")

    def test_get_weather_raises_value_error_when_response_is_not_valid_json(self):
        mock_response = Mock()
        mock_response.json.side_effect = ValueError("invalid json")

        with patch("meteo.requests.get", return_value=mock_response):
            with self.assertRaises(ValueError) as context:
                meteo.get_weather("demo-key", "Rome")

        self.assertEqual(
            str(context.exception),
            "La risposta del servizio meteo non e in formato JSON valido.",
        )

    def test_get_weather_raises_value_error_when_response_payload_is_incomplete(self):
        mock_response = Mock()
        mock_response.json.return_value = {
            "location": {"name": "Rome", "country": "Italy"},
            "current": {"temp_c": 22.0, "temp_f": 71.6},
        }

        with patch("meteo.requests.get", return_value=mock_response):
            with self.assertRaises(ValueError) as context:
                meteo.get_weather("demo-key", "Rome")

        self.assertEqual(
            str(context.exception),
            "La risposta del servizio meteo non contiene la descrizione del meteo.",
        )

    def test_get_weather_propagates_timeout_error(self):
        with patch("meteo.requests.get", side_effect=requests.exceptions.Timeout):
            with self.assertRaises(requests.exceptions.Timeout):
                meteo.get_weather("demo-key", "Rome")

    def test_build_weather_summary_returns_display_data(self):
        weather_data = {
            "location": {"name": "Rome", "country": "Italy"},
            "current": {
                "temp_c": 22.0,
                "temp_f": 71.6,
                "condition": {"text": "Sunny"},
            },
        }

        result = meteo.build_weather_summary(weather_data)

        self.assertEqual(
            result,
            {
                "place": "Rome, Italy",
                "condition": "Sunny",
                "temp_c": 22.0,
                "temp_f": 71.6,
            },
        )

    def test_build_weather_summary_raises_key_error_when_location_is_missing(self):
        weather_data = {
            "current": {
                "temp_c": 22.0,
                "temp_f": 71.6,
                "condition": {"text": "Sunny"},
            },
        }

        with self.assertRaises(KeyError):
            meteo.build_weather_summary(weather_data)

    def test_build_weather_summary_handles_special_characters_in_location(self):
        weather_data = {
            "location": {"name": "São Paulo", "country": "Brasil"},
            "current": {
                "temp_c": 25.5,
                "temp_f": 77.9,
                "condition": {"text": "Partly cloudy"},
            },
        }

        result = meteo.build_weather_summary(weather_data)

        self.assertEqual(result["place"], "São Paulo, Brasil")


class TestFormatWeatherSummary(unittest.TestCase):
    def test_format_weather_summary_returns_formatted_string(self):
        weather_data = {
            "location": {"name": "Rome", "country": "Italy"},
            "current": {
                "temp_c": 22.0,
                "temp_f": 71.6,
                "condition": {"text": "Sunny"},
            },
        }

        result = meteo.format_weather_summary(weather_data)

        expected = (
            "Meteo attuale per Rome, Italy:\n"
            "Condizione: Sunny\n"
            "Temperatura: 22.0 °C\n"
            "Temperatura: 71.6 °F"
        )
        self.assertEqual(result, expected)

    def test_format_weather_summary_handles_negative_temperatures(self):
        weather_data = {
            "location": {"name": "Moscow", "country": "Russia"},
            "current": {
                "temp_c": -15.5,
                "temp_f": 4.1,
                "condition": {"text": "Snow"},
            },
        }

        result = meteo.format_weather_summary(weather_data)

        self.assertIn("Temperatura: -15.5 °C", result)
        self.assertIn("Temperatura: 4.1 °F", result)
        self.assertIn("Moscow, Russia", result)
        self.assertIn("Condizione: Snow", result)

    def test_format_weather_summary_handles_long_condition_descriptions(self):
        weather_data = {
            "location": {"name": "London", "country": "UK"},
            "current": {
                "temp_c": 12.0,
                "temp_f": 53.6,
                "condition": {"text": "Patchy rain possible with thunderstorms"},
            },
        }

        result = meteo.format_weather_summary(weather_data)

        self.assertIn("Condizione: Patchy rain possible with thunderstorms", result)
        self.assertIn("London, UK", result)


class TestMainCli(unittest.TestCase):
    def test_main_cli_shows_error_when_api_key_is_missing(self):
        with patch.dict(os.environ, {}, clear=True), patch("meteo.getpass.getpass", return_value="   "), patch(
            "sys.stdout", new_callable=io.StringIO
        ) as fake_output:
            meteo.main_cli()

        self.assertIn(
            "Errore: devi inserire una API key valida o configurare la variabile d'ambiente WEATHERAPI_KEY.",
            fake_output.getvalue(),
        )

    def test_main_cli_shows_error_when_city_is_missing(self):
        with patch.dict(os.environ, {}, clear=True), patch(
            "meteo.getpass.getpass", return_value="demo-key"
        ), patch("builtins.input", side_effect=["   "]), patch(
            "sys.stdout", new_callable=io.StringIO
        ) as fake_output:
            meteo.main_cli()

        self.assertIn(
            "Errore: il nome della citta non puo essere vuoto.",
            fake_output.getvalue(),
        )

    def test_main_cli_prints_weather_summary_when_request_succeeds(self):
        fake_weather_data = {
            "location": {"name": "Rome", "country": "Italy"},
            "current": {
                "temp_c": 22.0,
                "temp_f": 71.6,
                "condition": {"text": "Sunny"},
            },
        }

        with patch.dict(os.environ, {}, clear=True), patch(
            "meteo.getpass.getpass", return_value="demo-key"
        ), patch("builtins.input", side_effect=["Rome"]), patch(
            "meteo.get_weather", return_value=fake_weather_data
        ), patch("sys.stdout", new_callable=io.StringIO) as fake_output:
            meteo.main_cli()

        output = fake_output.getvalue()
        self.assertIn("Meteo attuale per Rome, Italy:", output)
        self.assertIn("Condizione: Sunny", output)
        self.assertIn("Temperatura: 22.0 °C", output)
        self.assertIn("Temperatura: 71.6 °F", output)

    def test_main_cli_shows_message_when_timeout_occurs(self):
        with patch.dict(os.environ, {}, clear=True), patch(
            "meteo.getpass.getpass", return_value="demo-key"
        ), patch("builtins.input", side_effect=["Rome"]), patch(
            "meteo.get_weather", side_effect=requests.exceptions.Timeout
        ), patch("sys.stdout", new_callable=io.StringIO) as fake_output:
            meteo.main_cli()

        self.assertIn(
            "Errore di rete: la richiesta ha impiegato troppo tempo.",
            fake_output.getvalue(),
        )

    def test_main_cli_reads_api_key_from_environment(self):
        fake_weather_data = {
            "location": {"name": "Rome", "country": "Italy"},
            "current": {
                "temp_c": 22.0,
                "temp_f": 71.6,
                "condition": {"text": "Sunny"},
            },
        }

        with patch.dict(os.environ, {"WEATHERAPI_KEY": "env-key"}, clear=True), patch(
            "meteo.getpass.getpass"
        ) as mock_getpass, patch("builtins.input", side_effect=["Rome"]), patch(
            "meteo.get_weather", return_value=fake_weather_data
        ) as mock_get_weather, patch("sys.stdout", new_callable=io.StringIO):
            meteo.main_cli()

        mock_getpass.assert_not_called()
        mock_get_weather.assert_called_once_with("env-key", "Rome")

    def test_main_cli_redacts_http_error_details(self):
        http_error = requests.exceptions.HTTPError(
            "401 Client Error: Unauthorized for url: https://api.weatherapi.com/v1/current.json?key=super-secret"
        )

        with patch.dict(os.environ, {}, clear=True), patch(
            "meteo.getpass.getpass", return_value="super-secret"
        ), patch("builtins.input", side_effect=["Rome"]), patch(
            "meteo.get_weather", side_effect=http_error
        ), patch("sys.stdout", new_callable=io.StringIO) as fake_output:
            meteo.main_cli()

        output = fake_output.getvalue()
        self.assertIn(meteo.HTTP_ERROR_MESSAGE, output)
        self.assertNotIn("super-secret", output)
        self.assertNotIn("api.weatherapi.com", output)

    def test_main_cli_redacts_generic_network_error_details(self):
        network_error = requests.exceptions.RequestException(
            "request failed for https://api.weatherapi.com/v1/current.json?key=super-secret"
        )

        with patch.dict(os.environ, {}, clear=True), patch(
            "meteo.getpass.getpass", return_value="super-secret"
        ), patch("builtins.input", side_effect=["Rome"]), patch(
            "meteo.get_weather", side_effect=network_error
        ), patch("sys.stdout", new_callable=io.StringIO) as fake_output:
            meteo.main_cli()

        output = fake_output.getvalue()
        self.assertIn(meteo.NETWORK_ERROR_MESSAGE, output)
        self.assertNotIn("super-secret", output)
        self.assertNotIn("api.weatherapi.com", output)


if __name__ == "__main__":
    unittest.main()
