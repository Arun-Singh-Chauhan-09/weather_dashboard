import requests

class WeatherAPI:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_current_url = "https://api.openweathermap.org/data/2.5/weather"
        self.base_forecast_url = "https://api.openweathermap.org/data/2.5/forecast"

    def fetch_current_weather(self, city):
        try:
            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric"
            }
            response = requests.get(self.base_current_url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError:
            raise Exception("City not found.")
        except requests.exceptions.ConnectionError:
            raise Exception("No internet connection.")
        except Exception as e:
            raise Exception(f"Error fetching current weather: {e}")

    def fetch_forecast(self, city):
        try:
            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric"
            }
            response = requests.get(self.base_forecast_url, params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            raise Exception(f"Error fetching forecast: {e}")