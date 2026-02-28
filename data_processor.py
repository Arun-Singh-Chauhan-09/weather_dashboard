from datetime import datetime
from collections import defaultdict


class WeatherDataProcessor:

    @staticmethod
    def process_current(data):
        sunrise = datetime.fromtimestamp(data["sys"]["sunrise"]).strftime("%H:%M")
        sunset = datetime.fromtimestamp(data["sys"]["sunset"]).strftime("%H:%M")

        return {
            "city": data["name"],
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "pressure": data["main"]["pressure"],
            "visibility": data.get("visibility", 0) / 1000,
            "description": data["weather"][0]["description"],
            "wind_speed": data["wind"]["speed"],
            "sunrise": sunrise,
            "sunset": sunset
        }

    @staticmethod
    def process_forecast(data):
        daily_temps = defaultdict(list)
        daily_humidity = defaultdict(list)

        for item in data["list"]:
            date = datetime.fromtimestamp(item["dt"]).strftime("%d %b")
            daily_temps[date].append(item["main"]["temp"])
            daily_humidity[date].append(item["main"]["humidity"])

        dates = []
        avg_temps = []
        avg_humidity = []

        for date in daily_temps:
            dates.append(date)
            avg_temps.append(sum(daily_temps[date]) / len(daily_temps[date]))
            avg_humidity.append(sum(daily_humidity[date]) / len(daily_humidity[date]))

        return dates[:5], avg_temps[:5], avg_humidity[:5]