"""Basic discrete particle swarm for the travelling salesman problem.

A velocity is a list of neighbouring swaps, and each particle follows the best tour nearby.
"""

import math
import random
import time

# HYPERPARAMETERS
max_it = 50000
num_parts = 30
delta = 50
theta = .3
alpha = .3
beta  = .4

# The map being solved, set by solve()
dist_matrix = []
num_cities = 0

#--------------------{Helpers}---------------------
# Gets the cost of any given tour, including the trip back to the first city
def get_cost(tour):
    return sum(dist_matrix[a][b] for a, b in zip(tour, tour[1:] + tour[:1]))

def generate_position(num_cities):
    # Creates num_cities permutations. Each permutation has the first city fixed to 0 as an anchor.
    position = [0] + random.sample(range(1, num_cities), num_cities-1)
    return position

def generate_velocity(num_cities):
    # Generates a set of atomic ammendments.
    velocity = []
    max_len = num_cities - 2
    vel_len = random.randint(0, max_len)
    for i in random.choices(range(1, num_cities-1), k=vel_len): # iterate a random number of times to generate a random length of atomic amendments
        velocity.append((i, i+1))
    return velocity


# Find the best particle in a population
def get_best_global(particles):
    best = (particles[0], get_cost(particles[0]["best-pos"])) # placeholder to set up flag for best
    for i in particles: # iterate through every particle
        challenger = (i, get_cost(i["best-pos"])) # set up a challenger, who will challenge the current best
        if challenger[1] < best[1]: # if the challenger has a tour with less cost than the current best
            best = challenger # the challenger is now the new best
    return best[0]["best-pos"][:]

def distance_between(tour_a, target_tour_b):
    tour_a_copy = tour_a[:]

    # Create position lookup dictionary - O(n) instead of O(n²)
    target_positions = {city: pos for pos, city in enumerate(target_tour_b)}

    swaps_needed = 0
    swap_sequence = []

    # perform a bubble sort on the copy, record each swap and the number of swaps needed to go from position1 to position2
    n = len(tour_a_copy)
    for i in range(n-1):
        for j in range(n-i-1):
            current_target_pos = target_positions[tour_a_copy[j]]
            next_target_pos = target_positions[tour_a_copy[j+1]]

            if current_target_pos > next_target_pos:
                swaps_needed += 1
                swap_sequence.append((j, j+1))
                tour_a_copy[j], tour_a_copy[j+1] = tour_a_copy[j+1], tour_a_copy[j]

    return swaps_needed, swap_sequence

def best_in_neighbourhood(particle, every_other_particle, delta):
    neighbourhood = []
    for i in every_other_particle:
        if distance_between(particle['current-pos'], i['current-pos'])[0] <= delta: # if within the neighbourhood region
            neighbourhood.append((i, get_cost(i['best-pos']))) # add to neighbourhood
    neighbourhood.append((particle, get_cost(particle['best-pos']))) # add original particle to be part of the neighbourhood (excluded from every_other_particle)

    # find the best particle in this neighbourhood
    min = neighbourhood[0]
    for i, v in enumerate(neighbourhood):
        if v[1] < min[1]:
            min = v
    return min[0]['best-pos'][:]

# apply the swaps held in velocities atomic ammendments. note in this implementation velocity atomic ammendments holds index positions to be swapped
def apply_swaps(position, velocity):
    copy = position[:]
    for i, v in velocity:
        copy[i], copy[v] = copy[v], copy[i]
    return copy

def multiply_velocity(velocity, fractional_value):
    # if the fractional value is less than 1, simply return the first floored elements
    if fractional_value <= 1:
        fractional_value = math.floor(fractional_value * len(velocity))
        return velocity[:fractional_value]

    # if its greater than 1, duplicate by the number of whole numbers, and add on the floored fractional remain and return
    else:
        whole = math.floor(fractional_value)
        frac = fractional_value - whole

        fractional_value = math.floor(frac * len(velocity))
        return (velocity * whole) + velocity[:fractional_value]

def particle_swarm(max_it, N, delta, theta, alpha, beta, seconds):
    particles = [] # all particles
    for i in range(N):
        pos = generate_position(num_cities) # generate a random position, where the first index is an anchor (for all cases city 0)
        # Each particle is represented as a dictionary, containing its current position, best position and velocity
        particle = {
            "current-pos" : pos[:], # initializing
            "best-pos" : pos[:], # initializing
            "velocity" : generate_velocity(num_cities)
        }
        particles.append(particle)

    best_global_pos = get_best_global(particles) # get the best particles position in the swarm

    _time = 0 # time t for recording a particles metadata for any given time.
    time_begin = time.process_time() # stopwatch to stop the loop once the CPU time runs out

    while (_time < max_it) and (time.process_time() - time_begin <= seconds):
        particles_t_plus_1 = [] # set of particles t+1 seconds ahead. (next time point)

        for i in range(N):
            n = best_in_neighbourhood(particles[i], particles[:i] + particles[i+1:], delta) # compute the neighbourhood of given particle

            # initialize two random values for alpha and beta
            epsilon = random.random()
            epsilon_prime = random.random()

            # inertia component
            inertia_component = list(multiply_velocity(particles[i]['velocity'], theta))

            # cognitive component (pull toward personal best)
            cognitive_distance = distance_between(particles[i]['current-pos'], particles[i]['best-pos'])[1]
            cognitive_component = list(multiply_velocity(cognitive_distance, alpha * epsilon))

            # social component (pull toward neighbourhood best)
            social_distance = distance_between(particles[i]['current-pos'], n)[1]
            social_component = list(multiply_velocity(social_distance, beta * epsilon_prime))

            # combine all components into new velocity, and apply previous velocity to update position
            new_vel = inertia_component + cognitive_component + social_component
            new_pos = apply_swaps(particles[i]['current-pos'], particles[i]['velocity'])

            # update the personal best, if new pos is better than personal best, new pos is now personal best
            new_best = particles[i]['best-pos']
            if get_cost(new_pos) < get_cost(particles[i]['best-pos']):
                new_best = new_pos[:]

            # update for the next time point
            particle_t_plus_1 = {
                "current-pos" : new_pos,
                "best-pos"    : new_best,
                "velocity"    : new_vel
            }

            particles_t_plus_1.append(particle_t_plus_1)


        # find the new best global pos
        challenger_best = get_best_global(particles_t_plus_1)
        if get_cost(challenger_best) < get_cost(best_global_pos):
            best_global_pos = challenger_best[:]

        # update particles for next time point
        particles = particles_t_plus_1[:]

        _time+=1
    return best_global_pos, get_cost(best_global_pos)

# distances is a square matrix, where distances[a][b] is the distance from city a to city b
def solve(distances, seconds=55):
    global dist_matrix, num_cities
    dist_matrix = distances
    num_cities = len(distances)
    swarm_size = 5 if num_cities > 100 else num_parts # each step is slow on a big map, so use fewer particles
    return particle_swarm(max_it, swarm_size, delta, theta, alpha, beta, seconds)
