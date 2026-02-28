import json
import os

class CityManager:
    def __init__(self, file_path="data/favourites.json"):
        self.file_path = file_path
        self.cities = self.load_cities()

    def load_cities(self):
        if not os.path.exists(self.file_path):
            return []
        try:
            with open(self.file_path, "r") as file:
                data = json.load(file)
                return data.get("cities", [])
        except json.JSONDecodeError:
            return []

    def save_cities(self):
        with open(self.file_path, "w") as file:
            json.dump({"cities": self.cities}, file, indent=4)

    def add_city(self, city):
        if city not in self.cities:
            self.cities.append(city)
            self.save_cities()

    def remove_city(self, city):
        if city in self.cities:
            self.cities.remove(city)
            self.save_cities()