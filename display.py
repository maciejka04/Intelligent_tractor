# display.py

import pygame
import random
import os
from constants import GRID_SIZE, TILE_SIZE, WIDTH, HEIGHT, IMAGES_NUMBER, WHITE, BLACK, GREEN, GREEN1, GREEN2, RED, YELLOW, ORANGE, INFO_PANEL_WIDTH
import setup
from setup import collected_tomato, collected_pepper, collected_pumpkin, fuel_message


def draw_dashed_border(screen, rect, color, dash_length=5, gap_length=5):
    x, y, w, h = rect
    for i in range(0, w, dash_length + gap_length):
        pygame.draw.line(screen, color, (x + i, y),
                         (x + min(i + dash_length, w), y), 4)
    for i in range(0, w, dash_length + gap_length):
        pygame.draw.line(screen, color, (x + i, y + h),
                         (x + min(i + dash_length, w), y + h), 4)
    for i in range(0, h, dash_length + gap_length):
        pygame.draw.line(screen, color, (x, y + i),
                         (x, y + min(i + dash_length, h)), 4)
    for i in range(0, h, dash_length + gap_length):
        pygame.draw.line(screen, color, (x + w, y + i),
                         (x + w, y + min(i + dash_length, h)), 4)


def draw_buttons(panel_x, font):
    global pressed_button
    button_width = 220
    button_height = 45
    button_margin = 10
    start_y = 550
    buttons = []

    button_texts = [
        "Zbieraj pomidory",
        "Zbieraj paprykę",
        "Zbieraj dynię",
        "Zatankuj",
        "Sadź rośliny (AG)"
    ]

    icons = [
        pygame.image.load("resources/pomidor_transp.png"),
        pygame.image.load("resources/papryka_transp.png"),
        pygame.image.load("resources/dynia_transp.png"),
        pygame.image.load("resources/paliwo_transp.png"),
        pygame.image.load("resources/Traktor_transp.png")
    ]
    icons = [pygame.transform.scale(icon, (20, 20))
             for icon in icons]  # Skalowanie ikon

    mouse_pos = pygame.mouse.get_pos()
    mouse_pressed = pygame.mouse.get_pressed()[0]

    for i, text in enumerate(button_texts):
        button_rect = pygame.Rect(
            panel_x + 20 + (button_width + button_margin) * (i // 2),
            start_y + 100 + (button_height + button_margin) * (i % 2),
            button_width,
            button_height
        )
        is_hovered = button_rect.collidepoint(mouse_pos)
        is_pressed = is_hovered and mouse_pressed
        if is_pressed:
            bg_color = (200, 200, 0, 255)
        elif is_hovered:
            bg_color = (255, 255, 100, 255)
        else:
            bg_color = YELLOW
        pygame.draw.rect(setup.screen, bg_color, button_rect)
        pygame.draw.rect(setup.screen, WHITE, button_rect, 1)

        # Rysowanie ikony
        icon_x = button_rect.x + 3  # Przesunięcie ikony w prawo
        icon_y = button_rect.centery - icons[i].get_height() // 2
        setup.screen.blit(icons[i], (icon_x, icon_y))

        text_surface = font.render(text, True, BLACK)
        text_rect = text_surface.get_rect(center=button_rect.center)
        text_rect.y += 3 if not is_pressed else 4
        setup.screen.blit(text_surface, text_rect)

        icon_x_right = button_rect.x + button_width - \
            icons[i].get_width() - 3  # Przesunięcie ikony na prawo
        icon_y_right = button_rect.centery - icons[i].get_height() // 2
        setup.screen.blit(icons[i], (icon_x_right, icon_y_right))

        draw_dashed_border(setup.screen, button_rect, ORANGE)
        buttons.append((button_rect, text))

    return buttons


# Functions to display grid and side panel on the screen in main loop
def draw_grid():
    setup.screen.fill(WHITE)
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE,
                               TILE_SIZE, TILE_SIZE)

            s = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            pygame.draw.rect(
                s, setup.grid_info[y][x]["color"], (0, 0, TILE_SIZE, TILE_SIZE))
            setup.screen.blit(s, rect.topleft)

            tile = setup.tiles[y][x]
            position = (x, y)
            crop_img = None

            if hasattr(tile, "zasiane_przez_ag") and tile.zasiane_przez_ag:
                crop_img = setup.transparent_crop_images.get(tile.name)
            elif tile.name == "Pomidory" and position not in setup.collected_tomato:
                crop_img = setup.crop_images.get(tile.name)
            elif tile.name == "Papryka" and position not in setup.collected_pepper:
                crop_img = setup.crop_images.get(tile.name)
            elif tile.name == "Dynia" and position not in setup.collected_pumpkin:
                crop_img = setup.crop_images.get(tile.name)
            elif tile.name in ["Droga", "Plot"]:
                crop_img = setup.crop_images.get(tile.name)
            elif tile.name == "StacjaPaliw":
                crop_img = setup.crop_images.get("StacjaPaliw")

            if crop_img:
                crop_img_scaled = pygame.transform.scale(
                    crop_img, (TILE_SIZE, TILE_SIZE))
                setup.screen.blit(crop_img_scaled, rect.topleft)

            if (x, y) == (setup.player_x, setup.player_y):
                rotated_player = pygame.transform.rotate(
                    setup.player_image, setup.player_angle)
                setup.screen.blit(rotated_player, rect.topleft)



def draw_side_panel():
    panel_x = WIDTH
    pygame.draw.rect(setup.screen, BLACK,
                     (panel_x, 0, INFO_PANEL_WIDTH, HEIGHT))

    font = pygame.font.Font(None, 30)
    info_text = font.render("INFORMACJE O POLU", True, WHITE)
    setup.screen.blit(info_text, (panel_x + 70, 10))

    # Pobranie danych dla aktualnej kratki
    soil = setup.field[setup.player_y][setup.player_x]
    tile = setup.tiles[setup.player_y][setup.player_x]
    weather_info = setup.weather
    tractor_info = setup.tractor
    quater_info = setup.quater

    tractor_x, tractor_y = setup.player_x, setup.player_y
    tractor_fuel = tractor_info.get_attribute('paliwo')

    # Wyświetlenie informacji o glebie
    text1 = font.render(
        f"Gleba: {soil.get_attribute('typ gleby')}", True, WHITE if setup.errors[tractor_y, tractor_x][3] == 0 else RED)
    text2 = font.render(
        f"Wilgotność: {soil.get_attribute('wilgotnosc')}", True, WHITE if setup.errors[tractor_y, tractor_x][2] == 0 else RED)
    text3 = font.render(
        f"Nawożenie: {soil.get_attribute('nawozenie')}", True, WHITE)

    # Wyświetlenie informacji o roślinie
    if tile.name in ["Dynia", "Papryka", "Pomidory"]:
        text4 = font.render(
            f"Roślina: {tile.name}", True, WHITE if setup.errors[tractor_y, tractor_x][0] == 0 else RED)
        text5 = font.render(
            f"Dojrzalosc: {tile.get_attribute('dojrzalosc')}", True, WHITE if setup.errors[tractor_y, tractor_x][1] == 0 else RED)
        text6 = font.render(
            f"Stan zdrowia: {tile.get_attribute('stan zdrowia')}", True, WHITE)
    else:
        # Wyświetlenie informacji o glebie
        text4 = font.render("", True, WHITE)
        text5 = font.render("", True, WHITE)
        text6 = font.render("", True, WHITE)

    # Wyświetlenie informacji o pogodzie
    text7 = font.render(
        f"Pogoda: {weather_info.get_attribute('typ pogody')}", True, WHITE)
    text8 = font.render(
        f"Temperatura: {weather_info.get_attribute('temperatura')}", True, WHITE)

    # Wyświetlenie informacji o traktorze
    text9 = font.render(f"Traktor: ({tractor_x}, {tractor_y})", True, WHITE)
    text10 = font.render(f"Paliwo: {tractor_fuel} l", True, WHITE)

    # Wyświetlenie informacji o kwartale
    text11 = font.render(
        f"Kwartal: {quater_info.get_attribute('kwartal')}", True, WHITE)

    # Wyświetlanie na panelu bocznym
    setup.screen.blit(text1, (panel_x + 20, 50))
    setup.screen.blit(text2, (panel_x + 20, 80))
    setup.screen.blit(text3, (panel_x + 20, 110))
    setup.screen.blit(text4, (panel_x + 20, 140))
    setup.screen.blit(text5, (panel_x + 20, 170))
    setup.screen.blit(text6, (panel_x + 20, 200))
    setup.screen.blit(text7, (panel_x + 20, 230))
    setup.screen.blit(text8, (panel_x + 20, 260))
    setup.screen.blit(text9, (panel_x + 20, 290))
    setup.screen.blit(text10, (panel_x + 20, 320))
    setup.screen.blit(text11, (panel_x + 20, 350))

    if len(collected_tomato) == sum([1 for row in setup.tiles for tile in row if tile.name == "Pomidory"]):
        message = font.render("Pomidory zebrane!", True, WHITE)
        setup.screen.blit(message, (panel_x + 20, 380))

    if len(collected_pepper) == sum([1 for row in setup.tiles for tile in row if tile.name == "Papryka"]):
        message = font.render("Papryka zebrana!", True, WHITE)
        setup.screen.blit(message, (panel_x + 20, 410))

    if len(collected_pumpkin) == sum([1 for row in setup.tiles for tile in row if tile.name == "Dynia"]):
        message = font.render("Dynia zebrana!", True, WHITE)
        setup.screen.blit(message, (panel_x + 20, 440))

    if (len(collected_tomato) == sum([1 for row in setup.tiles for tile in row if tile.name == "Pomidory"]) and
        len(collected_pepper) == sum([1 for row in setup.tiles for tile in row if tile.name == "Papryka"]) and
            len(collected_pumpkin) == sum([1 for row in setup.tiles for tile in row if tile.name == "Dynia"])):
        message = font.render("Zbiory zakończone!", True, WHITE)
        setup.screen.blit(message, (panel_x + 20, 470))

    if setup.fuel_message:
        message = font.render(setup.fuel_message, True, RED)
        setup.screen.blit(message, (panel_x + 20, 620))

    # Wyświetlenie zdjęć do klasyfikacji

    if tile.name != "Droga" and tile.name != "Plot" and tile.name != "StacjaPaliw":
        IMG_SIZE = 200
        vegetable_image = setup.images[tractor_y, tractor_x, 1]
        field_image = setup.images[tractor_y, tractor_x, 2]
        vegetable_image = pygame.image.load(vegetable_image).convert_alpha()
        field_image = pygame.image.load(field_image).convert_alpha()
        vegetable_image = pygame.transform.scale(
            vegetable_image, (IMG_SIZE, IMG_SIZE))
        field_image = pygame.transform.scale(field_image, (IMG_SIZE, IMG_SIZE))
        setup.screen.blit(vegetable_image, (panel_x + 20, 400))
        setup.screen.blit(field_image, (panel_x + IMG_SIZE + 100, 400))

    buttons = draw_buttons(panel_x, font)

    pygame.display.flip()
    return buttons
