"""Basic genetic algorithm for the travelling salesman problem.

Random starting tours, roulette selection, one-point crossover with repair, swap mutation.
"""

import random
import time

# HYPERPARAMETERS
pop_size = 100
mutation_probability = 0.35

# The map being solved, set by solve()
dist_matrix = []
num_cities = 0

#--------------------{Helpers}---------------------
# Gets the cost of any given tour, including the trip back to the first city
def get_cost(tour):
    return sum(dist_matrix[a][b] for a, b in zip(tour, tour[1:] + tour[:1]))

# Helper to verify all cities in a path are unique
def all_unique(lst):
    return len(lst) == len(set(lst))

def generate_initial_population(num_cities, population_size):
    # Creates "population_size" random permutations
    population = [random.sample(range(num_cities), num_cities) for x in range(population_size)]
    return population

#----------------------------{Parent selection suite}----------------------------
# Computes a score which determines fitness. Higher scores mean better fitness.
def compute_scores(population):
    scores = []
    for tour in population:
        cost = get_cost(tour) # Get the cost of a tour
        scores.append(1/(cost+1e-8)) # Add the inverse of a tour to the scores list, the higher the cost of a path the smaller the score and vice versa. (+1e-8 to prevent zero division)
    return scores

# roullete based selection
def selection(scores):
    idxs = list(range(len(scores))) # get the position of all the scores (note position of scores correspond to position of individuals in the population)
    selected_idxs = random.choices(idxs, weights=(scores), k=2) # Choose 2 indexes of members of the population weighted by their score
    return selected_idxs



#--------------------------{Child production suite}--------------------------
def repair(first_child, second_child):
    repair_child = first_child[:] # Create a copy of the first child, so that the second child can be repaired based off the first child
    repair_twin = second_child[:] # Create a copy of the second child, so that the first child can be repaired based off the second child
    for i, v in enumerate(first_child):
        if first_child.count(v) > 1: # If a duplicate city exists in a child
            # Loop through the copied second child starting at the first index, and change the duplicate city in the first child to any city in the second child which isnt already in the first child.
            for j in repair_twin:
                if j not in first_child:
                    first_child[i] = j
                    break
    # Exact same code / logic as the loop above
    for i, v in enumerate(second_child):
        if second_child.count(v) > 1:
            for j in repair_child:
                if j not in second_child:
                    second_child[i] = j
                    break


def mutate(child):
    # randomly selects two distinct indexes and swaps the verticies in those indexes held in the tour / child.
    swaps = random.sample(range(0,len(child)), 2)
    temp = child[swaps[0]]
    child[swaps[0]] = child[swaps[1]]
    child[swaps[1]] = temp

def crossover(father, mother, mutation_probability = 0.1):
    splitting_point = random.randint(1, len(father) - 2) # creates a splitting point anywhere after the first index, and before the last index

    # Fusing parents
    first_child = father[:splitting_point] + mother[splitting_point:] # Fuse starting with the father to the splitting point then mother
    second_child = mother[:splitting_point] + father[splitting_point:] # Fuse starting with the mother to the splitting point then the father

    if not all_unique(first_child) or not all_unique(second_child): # If either one of the children have duplicate cities, repair both of them.
        repair(first_child, second_child)

    # Finds the best fitting child out of the 2 based off the cost of their tours
    if get_cost(first_child) > get_cost(second_child):
        best_child = second_child
    else:
        best_child = first_child

    # If the random number generated is less than the mutation proabibility, mutate the child (works because random.random() is uniform)
    if random.random() < mutation_probability:
        mutate(best_child)

    return best_child

def genetic_algorithm(population_size, mutation_probability, seconds):
    population = generate_initial_population(num_cities, population_size) # Generate the first population
    best_tour = list(population[0]) # Flag for the current best tour, set to first member of population as placeholder
    time_begin = time.process_time() # Flag for timing the algorithm
    while (time.process_time() - time_begin < seconds): # Stop once the CPU time runs out
        new_population = []
        scores = compute_scores(population) # Scores of the entire population
        # Generate the next generation of indivduals
        for j in range(population_size):
            selected_idx = selection(scores) # Select 2 individuals indexes weighted off their fitness, roullete style selection

            # Create 2 parents X and Y to produce 2 children
            father = list(population[selected_idx[0]])
            mother = list(population[selected_idx[1]])

            # Best child out of the 2 children produced
            child = crossover(father, mother, mutation_probability)

            # Add new child to the new population
            new_population.append(child)

        population = new_population # Update the population to turn children into potential parents

        # Save the best individual found across all generations in memory
        scores = compute_scores(population)
        best_idx = max(range(len(scores)), key=lambda i: scores[i])
        current_best_tour = population[best_idx][:]

        if get_cost(current_best_tour) < get_cost(best_tour):
            best_tour = list(current_best_tour)

    cost = get_cost(best_tour)
    return best_tour, cost

# distances is a square matrix, where distances[a][b] is the distance from city a to city b
def solve(distances, seconds=55):
    global dist_matrix, num_cities
    dist_matrix = distances
    num_cities = len(distances)
    return genetic_algorithm(pop_size, mutation_probability, seconds)
