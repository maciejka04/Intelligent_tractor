import random
from constants import GRID_SIZE


class Individual:
    def __init__(self, grid):
        self.grid = grid
        self.fitness = None

def generate_initial_population(base_map, num_individuals=25):
    empty_positions = [
        (x, y) for y in range(len(base_map))
        for x in range(len(base_map[0]))
        if base_map[y][x] is not None and base_map[y][x].name == "Puste"
    ]

    if not empty_positions:
        print("Brak pustych pól — nie da się przeprowadzić sadzenia!")
        return []

    population = []
    for _ in range(num_individuals):
        new_grid = [[
            tile.name if tile is not None and tile.name != "Puste" else random.choice(["Pomidory", "Papryka", "Dynia"])
            for tile in row
        ] for row in base_map]
        population.append(Individual(new_grid))

    return population


def crossover(ind1, ind2):
    y_split = random.randint(1, GRID_SIZE - 2)
    child_grid1 = []
    child_grid2 = []

    for y in range(GRID_SIZE):
        if y < y_split:
            child_grid1.append(ind1.grid[y].copy())
            child_grid2.append(ind2.grid[y].copy())
        else:
            child_grid1.append(ind2.grid[y].copy())
            child_grid2.append(ind1.grid[y].copy())

    return Individual(child_grid1), Individual(child_grid2)


def evaluate(individual):
    grid = individual.grid
    penalty = 0
    bonus = 0

    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            plant = grid[y][x]

            if plant in ["Pomidory", "Papryka", "Dynia"]:
                bonus += 1

            if plant == "Dynia":
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE:
                        if grid[ny][nx] == "Papryka":
                            penalty += 3 # kara gdy papryka obok dyni
                        if grid[ny][nx] == "Plot":
                            bonus += 2 # bonus jak dynia obok plotu
                        
            if plant == "Pomidory":
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE:
                        if grid[ny][nx] == "Droga": 
                            penalty += 10 # kara gdy pomidor obok drogi

    fitness = bonus - penalty
    individual.fitness = fitness
    return fitness



def mutate(individual, mutation_rate=0.05):
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            current = individual.grid[y][x]
            if current in ["Pomidory", "Papryka", "Dynia"]:
                if random.random() < mutation_rate:
                    choices = ["Pomidory", "Papryka", "Dynia"]
                    choices.remove(current)  # nie zamieniaj na to samo
                    individual.grid[y][x] = random.choice(choices)
    individual.fitness = None


def run_genetic_algorithm(base_map, generations=25, population_size=25):
    population = generate_initial_population(base_map, population_size)
    if not population:
        return None

    best_overall = max(population, key=lambda ind: evaluate(ind), default=None)
    all_individuals = population.copy()

    for gen in range(generations):
        new_population = []

        for _ in range(population_size // 2):
            parent1, parent2 = random.sample(all_individuals, 2)

            if parent1 is None or parent2 is None:
                continue

            child1, child2 = crossover(parent1, parent2)

            ### MUTACJA
            mutate(child1)
            mutate(child2)

            new_population.append(child1)
            new_population.append(child2)


        if not new_population:
            print(f"Generacja {gen+1}: nie udało się stworzyć nowej populacji.")
            break

        population = new_population
        all_individuals.extend(new_population)

        current_best = max(population, key=lambda ind: evaluate(ind), default=None)
        if current_best and (best_overall is None or current_best.fitness > best_overall.fitness):
            best_overall = current_best


    all_individuals_sorted = sorted(
        all_individuals,
        key=lambda ind: ind.fitness if ind.fitness is not None else evaluate(ind),
        reverse=True
    )
    print(f"\nLiczba wszystkich osobników (wszystkie generacje): {len(all_individuals)}")

    print("Top 5 najlepszych osobników z CAŁOŚCI (globalnie):")
    for i, ind in enumerate(all_individuals_sorted[:5]):
        print(f"{i+1}. Fitness = {ind.fitness}")

    print(f"\nWYBRANY najlepszy osobnik (globalnie): Fitness = {best_overall.fitness}")

    print("\nFinalna siatka najlepszego osobnika:")
    for row in best_overall.grid:
        print(" ".join(
            plant[:2] if plant else "__"
            for plant in row
        ))

    return best_overall
