import threading
import tkinter as tk
from tkinter import ttk

import requests

from meteo import (
    HTTP_ERROR_MESSAGE,
    NETWORK_ERROR_MESSAGE,
    build_weather_summary,
    get_api_key_from_environment,
    get_weather,
)


class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Meteo WeatherAPI")
        self.root.geometry("520x360")
        self.root.minsize(460, 320)

        self.api_key_var = tk.StringVar(value=get_api_key_from_environment() or "")
        self.city_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Inserisci la tua API key e una citta.")
        self.place_var = tk.StringVar(value="-")
        self.condition_var = tk.StringVar(value="-")
        self.temp_c_var = tk.StringVar(value="-")
        self.temp_f_var = tk.StringVar(value="-")

        self._build_layout()

    def _build_layout(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        container = ttk.Frame(self.root, padding=18)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)

        input_frame = ttk.LabelFrame(container, text="Ricerca", padding=14)
        input_frame.grid(row=0, column=0, sticky="nsew")
        input_frame.columnconfigure(1, weight=1)

        ttk.Label(input_frame, text="API key").grid(row=0, column=0, sticky="w", pady=(0, 10))
        api_entry = ttk.Entry(input_frame, textvariable=self.api_key_var, show="*")
        api_entry.grid(row=0, column=1, sticky="ew", pady=(0, 10), padx=(12, 0))

        ttk.Label(input_frame, text="Citta").grid(row=1, column=0, sticky="w")
        city_entry = ttk.Entry(input_frame, textvariable=self.city_var)
        city_entry.grid(row=1, column=1, sticky="ew", padx=(12, 0))
        city_entry.bind("<Return>", self._on_enter_pressed)

        self.search_button = ttk.Button(input_frame, text="Cerca meteo", command=self.on_search)
        self.search_button.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(14, 0))

        status_label = ttk.Label(container, textvariable=self.status_var, anchor="w")
        status_label.grid(row=1, column=0, sticky="ew", pady=(12, 12))

        result_frame = ttk.LabelFrame(container, text="Risultato", padding=14)
        result_frame.grid(row=2, column=0, sticky="nsew")
        result_frame.columnconfigure(1, weight=1)
        container.rowconfigure(2, weight=1)

        self._add_result_row(result_frame, 0, "Localita", self.place_var)
        self._add_result_row(result_frame, 1, "Condizione", self.condition_var)
        self._add_result_row(result_frame, 2, "Temperatura °C", self.temp_c_var)
        self._add_result_row(result_frame, 3, "Temperatura °F", self.temp_f_var)

        api_entry.focus_set()

    def _add_result_row(self, parent, row_index, label_text, value_var):
        ttk.Label(parent, text=label_text).grid(row=row_index, column=0, sticky="w", pady=6)
        ttk.Label(parent, textvariable=value_var).grid(row=row_index, column=1, sticky="w", padx=(12, 0), pady=6)

    def _on_enter_pressed(self, _event):
        self.on_search()

    def on_search(self):
        api_key = self.api_key_var.get().strip()
        city = self.city_var.get().strip()

        if not api_key:
            self._show_error("Inserisci una API key valida.")
            return

        if not city:
            self._show_error("Inserisci il nome di una citta.")
            return

        self.search_button.config(state="disabled")
        self.status_var.set("Recupero dati in corso...")
        self._clear_result()

        worker = threading.Thread(target=self._fetch_weather, args=(api_key, city), daemon=True)
        worker.start()

    def _fetch_weather(self, api_key, city):
        try:
            weather_data = get_weather(api_key, city)
            summary = build_weather_summary(weather_data)
            self.root.after(0, self._show_result, summary)
        except requests.exceptions.Timeout:
            self.root.after(0, self._show_error, "La richiesta ha impiegato troppo tempo.")
        except requests.exceptions.ConnectionError:
            self.root.after(0, self._show_error, "Impossibile connettersi a Internet o al server.")
        except requests.exceptions.HTTPError:
            self.root.after(0, self._show_error, HTTP_ERROR_MESSAGE)
        except requests.exceptions.RequestException:
            self.root.after(0, self._show_error, NETWORK_ERROR_MESSAGE)
        except ValueError as error:
            self.root.after(0, self._show_error, f"Errore nei dati inseriti o nella risposta API: {error}")

    def _show_result(self, summary):
        self.place_var.set(summary["place"])
        self.condition_var.set(summary["condition"])
        self.temp_c_var.set(f"{summary['temp_c']} °C")
        self.temp_f_var.set(f"{summary['temp_f']} °F")
        self.status_var.set("Dati meteo aggiornati.")
        self.search_button.config(state="normal")

    def _show_error(self, message):
        self.status_var.set(message)
        self._clear_result()
        self.search_button.config(state="normal")

    def _clear_result(self):
        self.place_var.set("-")
        self.condition_var.set("-")
        self.temp_c_var.set("-")
        self.temp_f_var.set("-")


def run_app():
    root = tk.Tk()
    WeatherApp(root)
    root.mainloop()


if __name__ == "__main__":
    run_app()