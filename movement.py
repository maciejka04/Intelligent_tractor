# movement.py

import pygame
from constants import GRID_SIZE
import setup
from display import draw_grid, draw_side_panel
from setup import collected_tomato, collected_pepper, collected_pumpkin
from frames import Tile, Soil
import heapq
import ID3
from genetic_planting import run_genetic_algorithm
import random
import os
from classification import classify_vegetables_images
import numpy as np

model, vectorizer = ID3.train_and_get_model()
repair_queue = set()


# Functions to move traktor on the grid
##############################
def turn_left(angle):
    return (angle + 90) % 360


def turn_right(angle):
    return (angle - 90) % 360


def move_forward(x, y, angle):
    if angle == 0:      # Góra
        if y > 0:  # Możesz ruszyć w górę tylko, jeśli nie jesteś na samej górze
            y -= 1
    elif angle == 90:   # Lewo
        if x > 0:  # Możesz ruszyć w lewo tylko, jeśli nie jesteś na samej lewej krawędzi
            x -= 1
    elif angle == 180:  # Dół
        if y < GRID_SIZE - 1:  # Możesz ruszyć w dół tylko, jeśli nie jesteś na samej dolnej krawędzi
            y += 1
    elif angle == 270:  # Prawo
        if x < GRID_SIZE - 1:  # Możesz ruszyć w prawo tylko, jeśli nie jesteś na samej prawej krawędzi
            x += 1
    return x, y


def can_move_forward(x, y, angle):
    if angle == 0:      # Góra
        return y - 1 >= 0
    elif angle == 90:   # Lewo
        return x - 1 >= 0
    elif angle == 180:  # Dół
        return y + 1 < GRID_SIZE
    elif angle == 270:  # Prawo
        return x + 1 < GRID_SIZE
    return False


class Node:
    def __init__(self, state, parent=None, action=None):
        self.state = state
        self.parent = parent
        self.action = action

    def __lt__(self, other):
        return False


def succ(state):
    (x, y), angle = state
    result = []

    # Obrót w lewo
    new_angle = turn_left(angle)
    result.append(("obrót_lewo", ((x, y), new_angle)))

    # Obrót w prawo
    new_angle = turn_right(angle)
    result.append(("obrót_prawo", ((x, y), new_angle)))

    # Ruch do przodu, jeśli możliwy
    if can_move_forward(x, y, angle):
        nx, ny = move_forward(x, y, angle)
        result.append(("do_przodu", ((nx, ny), angle)))

    return result


def goal_test(state, plant, collected):
    (x, y), _ = state
    return setup.tiles[y][x].name == plant and (x, y) not in collected


def heuristic(state, target_positions):
    (x, y), _ = state
    return min(abs(x - tx) + abs(y - ty) for (tx, ty) in target_positions)


def path_cost(node):
    cost = 0
    while node.parent is not None:
        cost += step_cost(node.parent.state, node.action, node.state)
        node = node.parent
    return cost


def step_cost(state, action, new_state):
    x, y = state[0]
    if action in ["obrót_lewo", "obrót_prawo"]:
        x, y = new_state[0]
        return setup.tiles[y][x].get_cost_turn()
    return setup.tiles[y][x].get_cost()


def astar(start, plant, collected):
    fringe = []
    heapq.heappush(fringe, (0, Node(start)))
    explored = {}
    target_positions = [
        (x, y) for y in range(len(setup.tiles))
        for x in range(len(setup.tiles[0]))
        if setup.tiles[y][x].name == plant and (x, y) not in collected
    ]

    if not target_positions:
        print(f"Brak dostępnych pozycji dla rośliny: {plant}")
        return None

    while fringe:
        _, elem = heapq.heappop(fringe)

        if goal_test(elem.state, plant, collected):
            path = []
            while elem is not None:
                path.append((elem.action, elem.state))
                elem = elem.parent

            for step in reversed(path[:-1]):
                action, (pos, angle) = step
                x, y = pos
                tile_type = setup.tiles[y][x].name

            return list(reversed(path))[1:]

        explored[elem.state] = elem

        for action, new_state in succ(elem.state):
            action_cost = step_cost(elem.state, action, new_state)
            total_cost = path_cost(elem) + action_cost
            priority = total_cost + \
                heuristic(new_state, target_positions)

            (nx, ny), nangle = new_state
            tile_name = setup.tiles[ny][nx].name

            if new_state not in explored or total_cost < path_cost(explored[new_state]):
                child = Node(new_state, elem, action)
                heapq.heappush(fringe, (priority, child))

    return None
def astar_to_pos(start, target_pos):
    fringe = []
    heapq.heappush(fringe, (0, Node(start)))
    explored = {}

    while fringe:
        _, elem = heapq.heappop(fringe)
        (x, y), _ = elem.state

        if (x, y) == target_pos:
            # Odzyskaj ścieżkę
            path = []
            while elem is not None:
                path.append((elem.action, elem.state))
                elem = elem.parent
            return list(reversed(path))[1:]  # Bez pierwszego (None, start)

        explored[elem.state] = elem

        for action, new_state in succ(elem.state):
            action_cost = step_cost(elem.state, action, new_state)
            total_cost = path_cost(elem) + action_cost
            priority = total_cost + heuristic(new_state, [target_pos])

            if new_state not in explored or total_cost < path_cost(explored[new_state]):
                child = Node(new_state, elem, action)
                heapq.heappush(fringe, (priority, child))

    print(f"Nie można znaleźć ścieżki do pola {target_pos} do zebrania po nawożeniu.")
    return None


def collect_crop(plant, collected):
    left_behind = set()
    repair_queue = set()
    repair_collected = set()

    # Sprawdzamy paliwo na zbiór główny
    total_cost = total_fuel_cost(plant, collected)
    if setup.tractor.get_fuel() < total_cost:
        setup.fuel_message = (
            f"Za mało paliwa! Potrzebne: {total_cost}, dostępne: {setup.tractor.get_fuel()}. "
            f"Najpierw jedziemy zatankować."
        )
        print(setup.fuel_message)
        draw_side_panel()
        go_to_station()

        total_cost = total_fuel_cost(plant, collected)
        if setup.tractor.get_fuel() < total_cost:
            print("Nadal za mało paliwa mimo tankowania – zbiór przerwany.")
            return

    # Główna pętla zbioru
    while True:
        start_state = ((setup.player_x, setup.player_y), setup.player_angle)
        pathway = astar(start_state, plant, collected.union(left_behind))

        if not pathway:
            print(f"Wszystkie {plant.lower()} zebrane lub pominięte!")
            break

        for akcja, _ in pathway:
            pygame.time.delay(150)
            make_a_move(akcja)
            draw_grid()
            draw_side_panel()

            soil = setup.field[setup.player_y][setup.player_x]
            tile = setup.tiles[setup.player_y][setup.player_x]

            attributes = {
                "pogoda": setup.weather.get_attribute('typ pogody'),
                "temperatura": setup.weather.get_attribute('temperatura'),
                "stan_gleby": soil.get_attribute('typ gleby'),
                "dojrzalosc": tile.get_attribute('dojrzalosc'),
                "paliwo": 'Tak',
                "kwartal": setup.quater.get_attribute('kwartal'),
                "kiedy_ostatnio_byl_nawoz": soil.get_attribute('nawozenie'),
                "stan_zdrowia": tile.get_attribute('stan zdrowia')
            }
            print(attributes)

            if tile.name == plant and (setup.player_x, setup.player_y) not in collected:
                decision = ID3.classify(attributes, model, vectorizer)

                if decision == "Tak":
                    collected.add((setup.player_x, setup.player_y))
                    setup.tiles[setup.player_y][setup.player_x] = Tile("Puste")
                    print(f"Traktor zdecydował, że zbiera {plant}.")
                else:
                    print(f"Traktor zdecydował, że nie zbiera {plant}.")

                    soil_need_fertilizer = soil.get_attribute('nawozenie') in ['Dawno', 'Bardzo dawno']
                    crop_need_protection = tile.get_attribute('stan zdrowia') in ['Zły', 'Średni']

                    if soil_need_fertilizer:
                        print(f"Traktor stosuje nawóz na polu ({setup.player_x}, {setup.player_y})")
                        soil.set_attribute('nawozenie', 'Ostatnio')

                    if crop_need_protection:
                        print(f"Traktor stosuje środki ochrony roślin na polu ({setup.player_x}, {setup.player_y})")
                        tile.set_attribute('stan zdrowia', 'Dobry')

                    repair_queue.add((setup.player_x, setup.player_y))
                    left_behind.add((setup.player_x, setup.player_y))

        if not pathway:
            break

    # Przed zbiorem pól z repair_queue sprawdzamy paliwo na ten etap
    if repair_queue:
        print("Sprawdzam paliwo na zbiór pól z repair_queue...")

        # Obliczamy potrzebny koszt paliwa na zbiór pól z repair_queue i powrót do stacji
        def total_fuel_cost_repair():
            total_cost = 0
            current_state = ((setup.player_x, setup.player_y), setup.player_angle)
            repair_list = repair_queue.copy()
            collected_repair = set()

            while repair_list:
                closest_pos = None
                closest_path = None
                closest_cost = float('inf')

                for pos in repair_list:
                    path = astar_to_pos(current_state, pos)
                    if path:
                        cost = fuel_for_pathway(path)
                        if cost < closest_cost:
                            closest_cost = cost
                            closest_path = path
                            closest_pos = pos

                if closest_path is None:
                    break

                total_cost += closest_cost
                current_state = closest_path[-1][1]
                collected_repair.add(closest_pos)
                repair_list.remove(closest_pos)

            total_cost += feul_return_to_station(current_state)
            return total_cost

        repair_cost = total_fuel_cost_repair()

        if setup.tractor.get_fuel() < repair_cost:
            print(f"Za mało paliwa na zbiór pól repair_queue! Potrzebne: {repair_cost}, dostępne: {setup.tractor.get_fuel()}. Tankowanie...")
            go_to_station()

            repair_cost = total_fuel_cost_repair()
            if setup.tractor.get_fuel() < repair_cost:
                print("Nadal za mało paliwa mimo tankowania – zbiór pól repair_queue przerwany.")
                return

        print("Wystarczająco paliwa na zbiór repair_queue, zaczynam zbiór po nawożeniu...")

        for pos in list(repair_queue):
            x, y = pos
            if (x, y) in collected or (x, y) in repair_collected:
                print(f"Pole ({x}, {y}) już wcześniej zebrane – pominięto.")
                continue

            start_state = ((setup.player_x, setup.player_y), setup.player_angle)
            path = astar_to_pos(start_state, pos)

            if not path:
                print(f"Nie można znaleźć ścieżki do pola {pos} do zebrania po nawożeniu.")
                continue

            for akcja, _ in path:
                pygame.time.delay(150)
                make_a_move(akcja)
                draw_grid()
                draw_side_panel()

            # Ponownie decyzja
            soil = setup.field[y][x]
            tile = setup.tiles[y][x]
            attributes = {
                "pogoda": setup.weather.get_attribute('typ pogody'),
                "temperatura": setup.weather.get_attribute('temperatura'),
                "stan_gleby": soil.get_attribute('typ gleby'),
                "dojrzalosc": tile.get_attribute('dojrzalosc'),
                "paliwo": 'Tak',
                "kwartal": setup.quater.get_attribute('kwartal'),
                "kiedy_ostatnio_byl_nawoz": soil.get_attribute('nawozenie'),
                "stan_zdrowia": tile.get_attribute('stan zdrowia')
            }

            decision = ID3.classify(attributes, model, vectorizer)
            if decision == "Tak":
                collected.add((x, y))
                repair_collected.add((x, y))
                setup.tiles[y][x] = Tile("Puste")
                print(f"Po nawożeniu traktor zebrał pole ({x}, {y}).")
            else:
                print(f"Po nawożeniu traktor nadal nie zbiera pola ({x}, {y}).")



def get_tile_fuel_cost(tile):
    koszty = {
        "Plot": 9999,
        "Droga": 1,
        "Puste": 2,
        "Dynia": 5,
        "Papryka": 5,
        "Pomidory": 5,
        "StacjaPaliw": 1
    }
    return koszty.get(tile.name, 2)  # domyślnie 2, jeśli typ pola nieznan


def get_tile_turn_cost(tile):
    koszty_obrotu = {
        "Plot": 9999,
        "Droga": 1,
        "Puste": 20,
        "Dynia": 5,
        "Papryka": 5,
        "Pomidory": 5,
        "StacjaPaliw": 1
    }
    return koszty_obrotu.get(tile.name, 2)


def make_a_move(akcja):
    tile = setup.tiles[setup.player_y][setup.player_x]
    if akcja == "obrót_lewo":
        setup.player_angle = turn_left(setup.player_angle)
        setup.tractor.set_fuel(
            setup.tractor.get_fuel() - get_tile_turn_cost(tile))
    elif akcja == "obrót_prawo":
        setup.player_angle = turn_right(setup.player_angle)
        setup.tractor.set_fuel(
            setup.tractor.get_fuel() - get_tile_turn_cost(tile))
    elif akcja == "do_przodu":
        if can_move_forward(setup.player_x, setup.player_y, setup.player_angle):
            x_before, y_before = setup.player_x, setup.player_y
            setup.player_x, setup.player_y = move_forward(
                setup.player_x, setup.player_y, setup.player_angle)
            tile = setup.tiles[setup.player_y][setup.player_x]
            setup.tractor.set_fuel(
                setup.tractor.get_fuel() - get_tile_fuel_cost(tile))
    else:
        print(f"Nieznana akcja: {akcja}")

    draw_grid()
    draw_side_panel()
    pygame.time.delay(100)

#oblicza koszt paliwa dla sciezki 
def fuel_for_pathway(sciezka):
    cost = 0
    for action, state in sciezka:
        x, y = state[0]
        tile = setup.tiles[y][x]
        if action in ["obrót_lewo", "obrót_prawo"]:
            cost += get_tile_turn_cost(tile)
        elif action == "do_przodu":
            cost += get_tile_fuel_cost(tile)
    return cost

#oblicza koszt powrotu do stacji paliw
def feul_return_to_station(state):
    """Oblicza koszt paliwa potrzebny do powrotu do stacji paliw z danego stanu."""
    original_name = setup.tiles[0][0].name
    setup.tiles[0][0].name = "StacjaPaliw"

    path = astar(state, "StacjaPaliw", set())
    cost = 0
    if path:
        cost = fuel_for_pathway(path)

    setup.tiles[0][0].name = original_name
    return cost

#calkowity koszt paliwa
def total_fuel_cost(plant, collected):
    """Oblicza koszt paliwa dla zbiorów i powrotu do stacji w najgorszym przypadku."""
    cost_of_crops = 0
    start_state = ((setup.player_x, setup.player_y), setup.player_angle)
    other_fields = [
        (x, y) for y in range(len(setup.tiles))
        for x in range(len(setup.tiles[0]))
        if setup.tiles[y][x].name == plant and (x, y) not in collected
    ]

    if not other_fields:
        # Jeśli brak roślin, sprawdź koszt powrotu z obecnej pozycji
        return feul_return_to_station(start_state)

    # Symulacja zbierania
    collected_t = collected.copy()
    current_state = start_state
    for _ in range(len(other_fields)):
        path = astar(current_state, plant, collected_t)
        if not path:
            break
        cost_of_crops += fuel_for_pathway(path)
        current_state = path[-1][1]
        (x, y), _ = current_state
        collected_t.add((x, y))

    # Oblicz koszt powrotu dla każdej możliwej pozycji końcowej
    cost_of_return = []
    for (x, y) in other_fields:
        # Kąt 0, można by testować różne kąty dla większej dokładności
        state = ((x, y), 0)
        costs = feul_return_to_station(state)
        cost_of_return.append(costs)

    # Wybierz największy koszt powrotu (najgorszy przypadek)
    cost_of_return = max(cost_of_return) if cost_of_return else 0

    return cost_of_crops + cost_of_return


def go_to_station():
    original_name = setup.tiles[0][0].name
    setup.tiles[0][0].name = "STACJA_PALIW"

    start_state = ((setup.player_x, setup.player_y), setup.player_angle)
    path = astar(start_state, "STACJA_PALIW", set())

    setup.tiles[0][0].name = original_name

    if not path:
        print("Nie można znaleźć ścieżki do stacji paliw!")
        return

    for akcja, _ in path:
        pygame.time.delay(150)
        make_a_move(akcja)
        draw_grid()
        draw_side_panel()

    if (setup.player_x, setup.player_y) == (0, 0):
        setup.tractor.set_fuel(900)
        setup.fuel_message = ""  # Czyść komunikat po zatankowaniu
        print("Bak paliwa uzupełniony do pełna!")
        draw_side_panel()


def handle_keyboard_movement(key):

    if key == pygame.K_LEFT:
        setup.player_angle = turn_left(setup.player_angle)
    elif key == pygame.K_RIGHT:
        setup.player_angle = turn_right(setup.player_angle)
    elif key == pygame.K_UP:
        if can_move_forward(setup.player_x, setup.player_y, setup.player_angle):
            setup.player_x, setup.player_y = move_forward(
                setup.player_x, setup.player_y, setup.player_angle)
        else:
            print("Nie można ruszyć dalej – krawędź planszy!")

    elif key == pygame.K_z:
        collect_crop("Pomidory", collected_tomato)
    elif key == pygame.K_k:
        collect_crop("Papryka", collected_pepper)
    elif key == pygame.K_p:
        collect_crop("Dynia", collected_pumpkin)
    elif key == pygame.K_t:
        go_to_station()

    # print(f"Pozycja gracza: {setup.player_x}, {setup.player_y}, kąt: {setup.player_angle}")

def plant_crops():
    print("Algorytm genetyczny dobiera rozmieszczenie sadzonek...")
    best_individual = run_genetic_algorithm(setup.tiles)

    if best_individual is None:
        print("Algorytm nie wygenerował żadnej propozycji sadzenia.")
        return

    veggie_dirs = {
        "Pomidory": ["tomato_ripe", "tomato_unripe"],
        "Papryka": ["pepper_ripe", "pepper_unripe"],
        "Dynia": ["pumpkin_ripe"] 
    }

    base_path = "datasets/vegetables/test"

    veggie_images = {}
    for veggie, folders in veggie_dirs.items():
        veggie_images[veggie] = []
        for folder in folders:
            folder_path = os.path.join(base_path, folder)
            images = [os.path.join(folder_path, f) for f in os.listdir(folder_path) if f.endswith(".jpg")]
            veggie_images[veggie].extend(images)

    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            if setup.tiles[y][x] is not None and setup.tiles[y][x].name == "Puste":
                suggested_crop = best_individual.grid[y][x]

                if suggested_crop not in veggie_images or not veggie_images[suggested_crop]:
                    print(f"Brak zdjęć dla {suggested_crop}, pomijam pole ({x},{y})")
                    continue

                selected_image = random.choice(veggie_images[suggested_crop])

                class_index = classify_vegetables_images([selected_image])[0]

                if suggested_crop == "Pomidory":
                    ripeness = "Tak" if class_index == 3 else "Nie"
                elif suggested_crop == "Papryka":
                    ripeness = "Tak" if class_index == 0 else "Nie"
                elif suggested_crop == "Dynia":
                    ripeness = "Tak"  
                else:
                    ripeness = "Nie"

                health = random.choice(["Dobry", "Średni", "Zły"])
                tile = Tile(suggested_crop)
                tile.set_attribute("dojrzalosc", ripeness)
                tile.set_attribute("stan zdrowia", health)
                tile.zasiane_przez_ag = True

                setup.tiles[y][x] = tile
                setup.grid_info[y][x]["color"] = (255, 255, 100, 255)
                setup.images[y][x][1] = selected_image

    draw_grid()
    draw_side_panel()
    print("Sadzonki zostały zaproponowane.")



###############################
