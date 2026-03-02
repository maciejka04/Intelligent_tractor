# setup.py
import pygame
import os
import random
import numpy as np
from constants import GRID_SIZE, TILE_SIZE, WIDTH, HEIGHT, IMAGES_NUMBER, WHITE, BLACK, GREEN, GREEN1, GREEN2, INFO_PANEL_WIDTH
from frames import Soil, Crop, Tractor, Weather, Tile, Quater
from classification import classify_vegetables_images, classify_fields_images, MultiOutputResNet

# Initial setup of the agent
pygame.init()
screen = pygame.display.set_mode((WIDTH + INFO_PANEL_WIDTH, HEIGHT))

# Style window
pygame.display.set_caption("Siatka z informacjami")
pygame.display.set_icon(pygame.image.load(
    os.path.join("resources", "Traktor_icon.png")))

# Assign colors and coords to grid
grid_info = [[{
    "color": random.choice([GREEN, GREEN1, GREEN2]),
    "coords": (j, i)
} for j in range(GRID_SIZE)] for i in range(GRID_SIZE)]

# Tworzenie gleby i roślin dla każdej kratki

field = [[Soil(random.randint(30, 70), random.choice(["Gliniasta", "Piaszczysta", "Żyzna"]))
         for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
tiles = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]

for y in range(GRID_SIZE):
    for x in range(GRID_SIZE):
        if x == GRID_SIZE // 2:  # pionowa droga na środku
            tiles[y][x] = Tile("Droga")
        elif y == GRID_SIZE // 2:  # poziomy płot na środku
            tiles[y][x] = Tile("Plot")


tiles[0][0] = Tile("StacjaPaliw")

tractor = Tractor()
weather = Weather(weather_type="Słonecznie")
quater = Quater()


# Prepare matrix for grid
grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
original_colors = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]

# Prepare matrix for grid images
images = np.zeros((GRID_SIZE, GRID_SIZE, IMAGES_NUMBER), dtype=object)
errors = np.zeros((GRID_SIZE, GRID_SIZE, 5), dtype=object)

# Load random vegetable images
vegetables_dirs = ["pepper_ripe", "pepper_unripe",
                   "pumpkin_ripe", "tomato_ripe", "tomato_unripe"]
vegetable_image_files = []
for directory in vegetables_dirs:
    vegetable_image_files += ["datasets/vegetables/test/" + directory + "/" + image_file for image_file in os.listdir(
        "datasets/vegetables/test/" + directory) if image_file.endswith(".jpg")]

print("Liczba obrazów warzyw:", len(vegetable_image_files))

vegetable_image_files = random.sample(
    vegetable_image_files, GRID_SIZE ** 2)

# Load random field images
field_image_files = ["datasets/fields/test/" + image_file for image_file in os.listdir(
    "datasets/fields/test") if image_file.endswith(".jpg")]
print("Liczba obrazów pól:", len(field_image_files))
field_image_files = random.choices(
    field_image_files, k=GRID_SIZE ** 2)

# Assign random vegetables and fields images to grid
k = 0
for j in range(GRID_SIZE):
    for i in range(GRID_SIZE):
        k += 1
        images[i, j, 1] = vegetable_image_files[k - 1]
        images[i, j, 2] = field_image_files[k - 1]


# Load traktor image
player_image = pygame.image.load(
    os.path.join("resources", "Traktor_transp.png"))
player_image = pygame.transform.scale(player_image, (TILE_SIZE, TILE_SIZE))

# Set traktor position and angle
player_x, player_y = GRID_SIZE // 2, GRID_SIZE // 2
player_angle = 0


collected_tomato = set()
collected_pepper = set()
collected_pumpkin = set()
fuel_message = ""

crop_images = {
    "Dynia": pygame.image.load(os.path.join("resources", "dynia.png")),
    "Papryka": pygame.image.load(os.path.join("resources", "papryka.png")),
    "Pomidory": pygame.image.load(os.path.join("resources", "pomidor.png")),
    "Droga": pygame.image.load(os.path.join("resources", "droga.png")),
    "Plot": pygame.image.load(os.path.join("resources", "plot.png")),
    "StacjaPaliw": pygame.image.load(os.path.join("resources", "paliwo.png")),
}

transparent_crop_images = {
    "Dynia": pygame.image.load(os.path.join("resources", "dynia_transp.png")),
    "Papryka": pygame.image.load(os.path.join("resources", "papryka_transp.png")),
    "Pomidory": pygame.image.load(os.path.join("resources", "pomidor_transp.png"))
}

# Classify vegetables images
print("Klasyfikacja obrazów warzyw...")
vegetables_classes = classify_vegetables_images(
    images[:, :, 1].flatten())
print("Klasyfikacja zakończona.")

for i in range(GRID_SIZE):
    for j in range(GRID_SIZE):
        if tiles[i][j] is not None:
            continue
        if vegetables_classes[i * GRID_SIZE + j] == 0:
            plant = "Papryka"
            ripeness = "Tak"
            health = random.choice(["Dobry", "Średni", "Zły"])
        elif vegetables_classes[i * GRID_SIZE + j] == 1:
            plant = "Papryka"
            ripeness = "Nie"
            health = random.choice(["Dobry", "Średni", "Zły"])
        elif vegetables_classes[i * GRID_SIZE + j] == 2:
            plant = "Dynia"
            ripeness = "Tak"
            health = random.choice(["Dobry", "Średni", "Zły"])
        elif vegetables_classes[i * GRID_SIZE + j] == 3:
            plant = "Pomidory"
            ripeness = "Tak"
            health = random.choice(["Dobry", "Średni", "Zły"])
        elif vegetables_classes[i * GRID_SIZE + j] == 4:
            plant = "Pomidory"
            ripeness = "Nie"
            health = random.choice(["Dobry", "Średni", "Zły"])
        crop = Crop(crop_type=plant,
                    ripeness=ripeness,
                    health=random.choice(["Dobry", "Średni", "Zły"]))
        tile = Tile(plant)
        tile.set_attribute(
            "dojrzalosc", crop.get_attribute("dojrzalosc"))
        tile.set_attribute(
            "stan zdrowia", crop.get_attribute("stan zdrowia"))
        tiles[i][j] = tile
        if plant == "Pomidory" and "tomato" not in images[i, j, 1]:
            errors[i, j, 0] = 1
        elif plant == "Papryka" and "pepper" not in images[i, j, 1]:
            errors[i, j, 0] = 1
        elif plant == "Dynia" and "pumpkin" not in images[i, j, 1]:
            errors[i, j, 0] = 1
        elif ripeness == "Nie" and "unripe" not in images[i, j, 1]:
            errors[i, j, 1] = 1
        elif ripeness == "Tak" and "unripe" in images[i, j, 1]:
            errors[i, j, 1] = 1

print("Klasyfikacja obrazów pól...")
fields_classes = classify_fields_images(
    images[:, :, 2].flatten())

for i in range(GRID_SIZE):
    for j in range(GRID_SIZE):
        if tiles[i][j].name == "Droga" or tiles[i][j].name == "Plot":
            continue
        if fields_classes[0][i * GRID_SIZE + j] == 0:
            moisture = "Sucha"
        elif fields_classes[0][i * GRID_SIZE + j] == 1:
            moisture = "Normalna"
        elif fields_classes[0][i * GRID_SIZE + j] == 2:
            moisture = "Wilgotna"
        if fields_classes[1][i * GRID_SIZE + j] == 0:
            soil_type = "Gliniasta"
        elif fields_classes[1][i * GRID_SIZE + j] == 1:
            soil_type = "Żyzna"
        elif fields_classes[1][i * GRID_SIZE + j] == 2:
            soil_type = "Piaszczysta"
        if fields_classes[2][i * GRID_SIZE + j] == 0:
            lighting = "Słonecznie"
        elif fields_classes[2][i * GRID_SIZE + j] == 1:
            lighting = "Pochmurnie"
        soil = Soil(moisture=moisture, soil_type=soil_type)
        tile = tiles[i][j]
        tile.set_attribute(
            "wilgotnosc", moisture)
        tile.set_attribute(
            "typ gleby", soil_type)
        field[i][j] = Soil(
            moisture=tiles[i][j].get_attribute("wilgotnosc"),
            soil_type=tiles[i][j].get_attribute("typ gleby")
        )
        if moisture == "Sucha" and "0" != os.path.basename(images[i, j, 2])[1]:
            errors[i, j, 2] = 1
        elif moisture == "Normalna" and "1" != os.path.basename(images[i, j, 2])[1]:
            errors[i, j, 2] = 1
        elif moisture == "Wilgotna" and "2" != os.path.basename(images[i, j, 2])[1]:
            errors[i, j, 2] = 1
        if soil_type == "Gliniasta" and "0" != os.path.basename(images[i, j, 2])[3]:
            errors[i, j, 3] = 1
        elif soil_type == "Żyzna" and "1" != os.path.basename(images[i, j, 2])[3]:
            errors[i, j, 3] = 1
        elif soil_type == "Piaszczysta" and "2" != os.path.basename(images[i, j, 2])[3]:
            errors[i, j, 3] = 1
        if lighting == "Słonecznie" and "0" != os.path.basename(images[i, j, 2])[5]:
            errors[i, j, 4] = 1
        elif lighting == "Pochmurnie" and "1" != os.path.basename(images[i, j, 2])[5]:
            errors[i, j, 4] = 1


"""
Ziemniaki = Pomidory
Kukurydza = Papryka
Pszenica = Dynia

Errors[x, y, 0] = Złe warzywo
Errors[x, y, 1] = Zła dojrzałość
Errors[x, y, 2] = Zła wilgotność
Errors[x, y, 3] = Zła gleba
Errors[x, y, 4] = Złe nasłonecznienie
"""
