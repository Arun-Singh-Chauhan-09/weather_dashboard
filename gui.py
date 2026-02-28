import tkinter as tk
from tkinter import messagebox
from weather_api import WeatherAPI
from city_manager import CityManager
from data_processor import WeatherDataProcessor
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import requests
from PIL import Image, ImageTk
from io import BytesIO


class WeatherGUI:
    def __init__(self, root, api_key):
        self.root = root
        self.root.title("Advanced Weather Dashboard")
        self.root.geometry("1200x700")

        self.api = WeatherAPI(api_key)
        self.city_manager = CityManager()
        self.chart_type = "temp"

        self.create_layout()

    # ---------------- Layout ---------------- #

    def create_layout(self):

        self.root.configure(bg="#1e1e2f")

        # Search Bar
        top = tk.Frame(self.root, bg="#1e1e2f")
        top.pack(pady=15)

        self.city_entry = tk.Entry(top, font=("Arial", 14), width=25)
        self.city_entry.grid(row=0, column=0, padx=10)

        tk.Button(top, text="Search", bg="#4CAF50", fg="white",
                  command=self.get_weather).grid(row=0, column=1)

        tk.Button(top, text="Toggle Chart", bg="#2196F3", fg="white",
                  command=self.toggle_chart).grid(row=0, column=2, padx=10)

        # Main container
        main = tk.Frame(self.root, bg="#1e1e2f")
        main.pack(fill="both", expand=True, padx=20)

        # LEFT PANEL
        self.left = tk.Frame(main, bg="#2b2b45", padx=20, pady=20)
        self.left.pack(side="left", fill="both", expand=True, padx=10)

        self.city_label = tk.Label(self.left, font=("Arial", 24, "bold"),
                                   bg="#2b2b45", fg="white")
        self.city_label.pack(pady=10)

        self.icon_label = tk.Label(self.left, bg="#2b2b45")
        self.icon_label.pack()

        self.temp_label = tk.Label(self.left, font=("Arial", 20),
                                   bg="#2b2b45", fg="#FFD700")
        self.temp_label.pack()

        self.details_label = tk.Label(self.left, font=("Arial", 12),
                                      bg="#2b2b45", fg="white", justify="left")
        self.details_label.pack(pady=10)

        # Favourite Buttons
        tk.Button(self.left, text="Add to Favourites",
                  bg="#ff9800", fg="white",
                  command=self.add_favourite).pack(pady=5)

        tk.Button(self.left, text="Remove Selected",
                  bg="#e53935", fg="white",
                  command=self.remove_favourite).pack(pady=5)

        tk.Label(self.left, text="Favourite Cities",
                 bg="#2b2b45", fg="white").pack(pady=5)

        self.fav_listbox = tk.Listbox(self.left, width=25)
        self.fav_listbox.pack(pady=5)
        self.fav_listbox.bind("<<ListboxSelect>>", self.load_selected_city)

        self.load_favourites()

        # RIGHT PANEL (Chart)
        self.right = tk.Frame(main, bg="#2b2b45", padx=10, pady=10)
        self.right.pack(side="right", fill="both", expand=True, padx=10)

        self.chart_canvas = None

    # ---------------- Weather ---------------- #

    def get_weather(self):
        city = self.city_entry.get().strip()
        if not city:
            messagebox.showerror("Error", "Enter city name")
            return

        try:
            current = self.api.fetch_current_weather(city)
            forecast = self.api.fetch_forecast(city)

            processed = WeatherDataProcessor.process_current(current)
            dates, temps, humidity = WeatherDataProcessor.process_forecast(forecast)

            self.dates = dates
            self.temps = temps
            self.humidity = humidity

            self.display_weather(processed, current["weather"][0]["icon"],
                                 processed["description"])
            self.plot_chart()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def display_weather(self, data, icon_code, description):

        self.city_label.config(text=data["city"])
        self.temp_label.config(text=f"{data['temperature']} °C")

        self.details_label.config(
            text=f"""
Condition: {data['description']}
Humidity: {data['humidity']}%
Pressure: {data['pressure']} hPa
Visibility: {data['visibility']} km
Wind Speed: {data['wind_speed']} m/s
Sunrise: {data['sunrise']}
Sunset: {data['sunset']}
"""
        )

        icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
        response = requests.get(icon_url)
        image = Image.open(BytesIO(response.content))
        photo = ImageTk.PhotoImage(image)

        self.icon_label.config(image=photo)
        self.icon_label.image = photo

    # ---------------- Chart ---------------- #

    def plot_chart(self):

        if self.chart_canvas:
            self.chart_canvas.get_tk_widget().destroy()

        fig = plt.Figure(figsize=(6, 4), dpi=100)
        ax = fig.add_subplot(111)

        if self.chart_type == "temp":
            ax.plot(self.dates, self.temps)
            ax.set_title("5-Day Average Temperature")
            ax.set_ylabel("Temperature (°C)")
        else:
            ax.plot(self.dates, self.humidity)
            ax.set_title("5-Day Average Humidity")
            ax.set_ylabel("Humidity (%)")

        ax.tick_params(axis='x', rotation=45)

        self.chart_canvas = FigureCanvasTkAgg(fig, self.right)
        self.chart_canvas.get_tk_widget().pack(fill="both", expand=True)
        self.chart_canvas.draw()

    def toggle_chart(self):
        self.chart_type = "humidity" if self.chart_type == "temp" else "temp"
        self.plot_chart()

    # ---------------- Favourites ---------------- #

    def add_favourite(self):
        city = self.city_entry.get().strip()
        if city:
            self.city_manager.add_city(city)
            self.load_favourites()

    def remove_favourite(self):
        selection = self.fav_listbox.curselection()
        if selection:
            city = self.fav_listbox.get(selection[0])
            self.city_manager.remove_city(city)
            self.load_favourites()

    def load_favourites(self):
        self.fav_listbox.delete(0, tk.END)
        for city in self.city_manager.cities:
            self.fav_listbox.insert(tk.END, city)

    def load_selected_city(self, event):
        selection = self.fav_listbox.curselection()
        if selection:
            city = self.fav_listbox.get(selection[0])
            self.city_entry.delete(0, tk.END)
            self.city_entry.insert(0, city)
            self.get_weather()