# frames.py

import random
from constants import GRID_SIZE


class Frame:
    def __init__(self, name, attributes=None):
        self.name = name
        self.attributes = attributes if attributes else {}

    def set_attribute(self, key, value):
        self.attributes[key] = value

    def get_attribute(self, key):
        return self.attributes.get(key, None)

# soil frame


class Soil(Frame):
    def __init__(self, moisture, soil_type):
        moisture_labels = ["Sucha", "Normalna", "Wilgotna"]
        super().__init__("Gleba", {
            "wilgotnosc": moisture,
            "nawozenie": random.choice(["Ostatnio", "Dawno", "Bardzo dawno"]),
            "typ gleby": soil_type
        })

# plant frame


class Crop(Frame):
    def __init__(self, crop_type, ripeness, health):
        crop_types_labels = ["Dynia", "Papryka", "Pomidory"]
        ripeness_labels = random.choice(["Tak", "Nie"])
        health_labels = random.choice(["Dobry", "Średni", "Zły"])
        super().__init__("Uprawa", {
            "typ uprawy": crop_type,
            "dojrzalosc": ripeness,
            "stan zdrowia": health
        })
        self.zebrane = False

# tractor frame


class Tractor(Frame):
    def __init__(self):
        super().__init__("Traktor", {
            "paliwo": random.randint(60, 600),
            "lokalizacja": (GRID_SIZE // 2, GRID_SIZE // 2)
        })

    def set_fuel(self, value):
        self.set_attribute("paliwo", value)

    def get_fuel(self):
        return self.get_attribute("paliwo")

# weather frame


class Weather(Frame):
    def __init__(self, weather_type):
        weather_types = ["Słonecznie", "Deszczowo", "Pochmurnie", "Wietrznie"]
        temperature_labels = ["Zimno", "Umiarkowanie", "Ciepło", "Gorąco"]

        #weather_type = random.choice(weather_types)
        temperature = random.choice(temperature_labels)
        super().__init__("Pogoda", {
            "temperatura": temperature,
            "typ pogody": weather_type
        })



class Quater(Frame):
    def __init__(self):
        quater_types = ["Pierwszy", "Drugi", "Trzeci", "Czwarty"]
        # quater_types = ["Czwarty"]
        # quater_type = random.choice(quater_types) # Zmienione, aby traktor zbierał warzywa niezaleznie od kwartału
        quater_type = "Drugi"
        super().__init__("Kwartal", {
            "kwartal": quater_type
        })


class Tile(Frame):
    def __init__(self, tile_type):
        costs = {
            "Plot": 9999,
            "Droga": 1,
            "Puste": 2,
            "Dynia": 5,
            "Papryka": 5,
            "Pomidory": 5,
            "StacjaPaliw": 1
        }
        cost_turn = {
            "Plot": 9999,
            "Droga": 1,
            "Puste": 20,
            "Dynia": 5,
            "Papryka": 5,
            "Pomidory": 5,
            "StacjaPaliw": 1
        }
        super().__init__(tile_type, {
            "cost": costs.get(tile_type, 1),
            "cost_turn": cost_turn.get(tile_type, 2)
        })

    def get_cost(self):
        return self.attributes["cost"]

    def get_cost_turn(self):
        return self.attributes["cost_turn"]
