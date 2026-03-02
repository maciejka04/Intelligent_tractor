# main.py

import pygame
import setup
from display import draw_grid, draw_side_panel
from movement import handle_keyboard_movement
from movement import collect_crop, go_to_station, plant_crops
from setup import collected_tomato, collected_pepper, collected_pumpkin
from classification import classify_vegetables_images, classify_fields_images, MultiOutputResNet

running = True
try:
    while running:
        # Rysowanie siatki i panelu bocznego
        draw_grid()
        buttons = draw_side_panel()

        # Obsługa zdarzeń
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                handle_keyboard_movement(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_pos = event.pos
                    for button_rect, button_text in buttons:
                        if button_rect.collidepoint(mouse_pos):
                            if button_text == "Zbieraj pomidory":
                                collect_crop("Pomidory", collected_tomato)
                            elif button_text == "Zbieraj dynię":
                                collect_crop("Dynia", collected_pumpkin)
                            elif button_text == "Zbieraj paprykę":
                                collect_crop("Papryka", collected_pepper)
                            elif button_text == "Zatankuj":
                                go_to_station()
                            elif button_text == "Sadź rośliny (AG)":
                                plant_crops()
                            break

        # Odświeżenie ekranu po przetworzeniu zdarzeń
        pygame.display.flip()

except Exception as e:
    print(f"Wystąpił błąd: {e}")
finally:
    pygame.quit()
