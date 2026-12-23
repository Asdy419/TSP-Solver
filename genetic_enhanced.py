"""Enhanced genetic algorithm for the travelling salesman problem.

Nearest neighbour seeding, tournament selection, OX4 crossover, 2-opt mutation and elitism.
"""

import math
import random
import time

# HYPERPARAMETERS
pop_size = 100
mutation_probability = 0.35 # Higher mutation rate compared to similar work. Other reports tend to set rate to ~15% as 2 children are produced, however my crossover returns only returns one child so ~2x mutation to account for that.
elites = 10 # Determiens top N individuals to keep for the next generation. In this case we keep the top 10 of each generation for the next.

# The map being solved, set by solve()
dist_matrix = []
num_cities = 0

#--------------------{Helpers}---------------------
# Gets the cost of any given tour, including the trip back to the first city
def get_cost(tour):
    return sum(dist_matrix[a][b] for a, b in zip(tour, tour[1:] + tour[:1]))

def generate_segment(tour):
    path_size = len(tour) # mother and father share same tour size

    segment_length = random.randint(1, path_size-1) # segments must have cities outside the segment

    start = random.randint(0, path_size - segment_length)
    end = start + segment_length - 1

    return (start, end)

#-----------------------{First population generation}----------------------
# nearest neighbour generator (used for seeding)
def nearest_neighbor():
    num_verticies = len(dist_matrix)
    start = random.randrange(num_verticies)
    visited = [False]*num_verticies
    tour = [start]
    visited[start] = True

    for i in range(num_verticies-1):
        best = min((x for x in range(num_verticies) if not visited[x]), key=lambda x: dist_matrix[tour[-1]][x]) # find the smalled unvisited city
        tour.append(best)
        visited[best] = True
    return tour


def generate_initial_population(num_cities, population_size):
    population = []
    # Inject ideal characteristics from tours produced by nearest neighbour into ~5% of the population, too many NN's may kill diversity and converge to local optimum.
    for i in range(math.ceil(0.05*population_size)):
        population.append(nearest_neighbor())
    # Fill rest with random permutations, in hopes a bad solution converges to global optimum
    while len(population) < population_size:
        population.append(random.sample(range(num_cities), num_cities))
    return population

#----------------------------{Parent selection suite}----------------------------
# Fitness function
def compute_scores(population):
    scores = []
    for tour in population:
        score = get_cost(tour)
        scores.append(1/(score+1e-8))
    return scores

# Tournament styled selection
def selection(scores):
    selected_idxs = random.sample(range(len(scores)), 3) # Select 3 random individuals from the population
    return max(selected_idxs, key=lambda i: scores[i]) # Return the index of the best of the 3 (based off their computed score)


#--------------------------{Child production suite}--------------------------
def inverted_displacement_mutation(child):
    splitting_points = generate_segment(child)
    segment = child[splitting_points[0]:splitting_points[1]+1]
    del child[splitting_points[0]:splitting_points[1]+1]

    displace_to = random.randrange(len(child) + 1)
    child[displace_to:displace_to] = reversed(segment)

# Performs first improving exchange of two-opt to mutate until solutions are two-opt optimal, then uses inverted_displacement_mutation if no better two-opts are found in an attempt to escape local optimum and still perform a mutation.
def mutate(child):
    n = len(child)
    # try to find a single two-opt move which improves tour cost, shuffle order so that no 2 improvements are the same
    indices = list(range(n-2))
    random.shuffle(indices)
    for i in indices:
        for j in range(i+2, n): # Ensure atleast 1 city between position i and j.
            if i==0 and j == n-1:
                continue
            next_j = (j+1) % n
            # calculate the improvement
            old = dist_matrix[child[i]][child[i+1]] + dist_matrix[child[j]][child[next_j]]
            new = dist_matrix[child[i]][child[j]] + dist_matrix[child[i+1]][child[next_j]]
            if new < old:
                # found an improvement - do the swap and return
                child[i+1:j+1] = child[i+1:j+1][::-1]
                return
    # No improvement found, perform a different mutation (tackle local optima convergence and guarantee mutation in 2-opt optimum case) (diversity injector)
    for i in range(3):
        inverted_displacement_mutation(child)

def ordered_crossover(father, mother, mutation_probability): # OX4 from paper, vary segment length and segment positions when extracting genes from father and mother
    splitting_points = (generate_segment(father), generate_segment(mother)) # generate 2 random segments

    first_child = ['#']*len(father)
    second_child = ['#']*len(mother)

    father_gene = father[splitting_points[0][0]:splitting_points[0][1]+1]
    mother_gene = mother[splitting_points[1][0]:splitting_points[1][1]+1]

    # insert genes for child 1 and child 2
    for i in range(len(father_gene)):
        first_child[i + splitting_points[0][0]] = father_gene[i]

    for i in range(len(mother_gene)):
        second_child[i + splitting_points[1][0]] = mother_gene[i]

    remaining_for_father = [] # for child which inherits father gene
    remaining_for_mother = [] # for child which inherts mother gene

    exclude = set(father_gene)
    exclude2 = set(mother_gene)

    # Find remaining elements to fill for both children
    for i in range(len(mother)): # Loop through however many times the father has a position marked as '#'
        remaining = (splitting_points[1][1] + i + 1) % (len(mother)) # Start from the end of the splitting point, circling back to the beginning of the list
        if mother[remaining] not in exclude:
            remaining_for_father.append(mother[remaining])

        remaining2 = (splitting_points[0][1] + i + 1) % (len(father))
        if father[remaining2] not in exclude2:
            remaining_for_mother.append(father[remaining2])

    # Fill the empty spots with the remaining elements scrapped from each respective chromosone
    for i in range(len(remaining_for_father)):
        remaining = (splitting_points[0][1] + i + 1) % (len(father))
        first_child[remaining] = remaining_for_father[i]

    for i in range(len(remaining_for_mother)):
        remaining = (splitting_points[1][1] + i + 1) % (len(mother))
        second_child[remaining] = remaining_for_mother[i]

    # Finds the best fitting child out of the 2
    if get_cost(first_child) < get_cost(second_child):
        best_child = first_child
    else:
        best_child = second_child

    if random.random() < mutation_probability:
        mutate(best_child)

    return best_child

def genetic_algorithm(population_size, mutation_probability, elites, seconds):
    population = generate_initial_population(num_cities, population_size) # Generate an initial population seeded with some nearest neighbour tours
    time_begin = time.process_time() # Store current CPU time
    best_tour = list(population[0]) # Flag for the current best tour, set to the first member of population as placeholder
    while (time.process_time() - time_begin < seconds): # Run main loop until the CPU time runs out to maximize convergence
        new_population = [] # Initialize the next generation
        scores = compute_scores(population) # get scores of previous generation

        # Elitism keeping elite individuals
        keepers = [population[i][:] for i in sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:elites]] # Keep the top 10 individuals from the previous population
        new_population = new_population + keepers # Add the top "elites" individuals from prev generation to the new population

        # Generate the next generation of indivduals
        while len(new_population) < population_size: # Fill remaining spots in new population
            # Select 2 individuals indexes weighted off their fitness, tournament style selection
            selected_idx_1 = selection(scores)
            selected_idx_2 = selection(scores)

            # Create 2 parents X and Y to produce 2 children
            father = population[selected_idx_1]
            mother = population[selected_idx_2]

            # Produce 2 children using ordered crossover, returns best of the 2 children
            child = ordered_crossover(father, mother, mutation_probability)

            # Add new child to the new population
            new_population.append(child)

        population = new_population  # Update the population to turn children into potential parents

        # Save the best individual found across all generations in memory
        scores = compute_scores(population)
        best_idx = max(range(len(scores)), key=lambda i: scores[i])
        current_best_tour = population[best_idx][:]

        if get_cost(current_best_tour) < get_cost(best_tour):
            best_tour = current_best_tour

    cost = get_cost(best_tour)
    return best_tour, cost

# distances is a square matrix, where distances[a][b] is the distance from city a to city b
def solve(distances, seconds=55):
    global dist_matrix, num_cities
    dist_matrix = distances
    num_cities = len(distances)
    return genetic_algorithm(pop_size, mutation_probability, elites, seconds)
