"""Enhanced discrete particle swarm for the travelling salesman problem.

A velocity is a list of city swaps found by sliding and reversing tours, with one 2-opt move
on the best tour in each round.
"""

import math
import random
import time

# HYPERPARAMETERS
max_it = 50000
num_parts = 30
theta = 0.3
learning_coefficient_1 = 0.3 # effictively just alpha from basic.
learning_coefficient_2 = .4 # effectively just beta from basic.

# The map being solved, set by solve()
dist_matrix = []
num_cities = 0

#--------------------{Helpers}---------------------
# Gets the cost of any given tour, including the trip back to the first city
def get_cost(tour):
    return sum(dist_matrix[a][b] for a, b in zip(tour, tour[1:] + tour[:1]))

# Helper which performs a single improving move if available, taken and reused from genetic_enhanced.py
def two_opt_single_move(child):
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
    # if no improvement is found, no change is made to the tour

# generate a set of positions which are comprised of random permutations
def generate_position(num_cities, population_size):
    population = []
    while len(population) < population_size:
        population.append(random.sample(range(num_cities), num_cities)) # generate random permutation tours
    return population

# generate sets of swaps randomly to initialize velocity
def generate_velocity(num_cities):
    vel = []
    for i in range(num_cities):
        city1, city2 = random.sample(range(num_cities), 2) # randomly select 2 distinct cities
        vel.append((city1, city2)) # append to the velocity list. Allow duplicates
    return vel

# applies the velocity, swapping cities
def apply_swaps(position, velocity):
    position_copy = position[:] # copy the position (prevent mutation)
    idx = {city: i for i, city in enumerate(position_copy)} # build hash map for each city
    for city1, city2 in velocity:
        icity1 = idx[city1] # get index of city
        icity2 = idx[city2] # get index of city
        position_copy[icity1], position_copy[icity2] = position_copy[icity2], position_copy[icity1] # apply the atomic amendment, swapping the cities based on their indexes
        idx[city1], idx[city2] = icity2, icity1
    return position_copy


# Find the best particle in a population
def get_best_global(particles):
    best = (particles[0], get_cost(particles[0]["best-pos"])) # placeholder to set up flag for best
    for i in particles: # iterate through every particle
        challenger = (i, get_cost(i["best-pos"])) # set up a challenger, who will challenge the current best
        if challenger[1] < best[1]: # if the challenger has a tour with less cost than the current best
            best = challenger # the challenger is now the new best
    return best[0]["best-pos"][:]

# slide operation, will slide every city by k positions
def SL(position, k):
    m = len(position)
    k %= m
    return position[k:] + position[:k]

# simply reverses a tour
def RE(position):
     return position[::-1]

#------------------------{SUB operator}-------------------------------------
# records pairs of cities which are different for the same position. i.e. [1, 5, 3, 4] [1, 3, 2, 6] would return [(5, 3), (3, 2), (4, 6)]

# helper peacewise function for SUB()
def P(x_ik, x_jm):
    if x_ik != x_jm: # if they arent the same, return them as a pair
        return (x_ik, x_jm)
    return None

def SUB(position1, position2):
    vel = []
    seen = set()
    for city1, city2 in zip(position1, position2):
        pair = P(city1, city2) # check if cities are different
        if (pair is not None) and (pair not in seen): # If there is a pair, and the pair doesn't already exist, add it to the velocity
            seen.add(pair)
            vel.append(pair)
    return vel


# Main operator for computing new velocities (via position difference)
def ODOT(position1, position2):
    m = len(position1)
    champion = SUB(position1, SL(RE(position2), 0)) # placeholder flag value
    # sliding a tours cities results in the same cost regardless, we try and slide and reverse a tour to generate the least number of atomic amendments which still represent the same transformation / velocity.

    # attempt to minimize the function SUB(position1, SL(RE(position2), i)) for a given l. Minimizing occurs based on cardinality of velocity.
    for l in range(m):
        challenger = SUB(position1, SL(RE(position2), l))
        if len(challenger) < len(champion): # if challenger has less atomic amendments
            champion = challenger # challenger is the new champion
    return champion # return the least number of atomic amendments


# multiplies a scalar by a velocity, limited between 0 and 1 as there is no benefit to duplicating atomic ammendments which do not assist a particle to move towards a better position
def MULT_VEL(velocity, phi):
    n = len(velocity)
    phi = min(phi, 1.0)
    k = int(math.floor(phi*n))
    return random.sample(velocity, k)

# Union the 2 velocities atomic ammendments together. Note we treat (city1, city2) and (city2, city1) as seperate ammendments (better performance in my testing for some reason?)
def ADD_VEL(velocity1, velocity2):
    out = []
    seen = set()
    for v in velocity1 + velocity2:
        if v not in seen:
            seen.add(v)
            out.append(v)
    return out

def particle_swarm(max_it, N, theta, learning_coefficient_1, learning_coefficient_2, seconds):
    particles = [] # all particles
    positions = generate_position(num_cities, N) # generate a random set of positions
    # set the components of each particle
    for i in positions:
        # Each particle is represented as a dictionary, containing its current position, best position and velocity
        particle = {
            "current-pos" : i[:], # initializing
            "best-pos" : i[:], # initializing
            "velocity" : generate_velocity(num_cities)
        }
        particles.append(particle)

    best_global_pos = get_best_global(particles) # get the best particles position in the swarm

    _time = 0 # time t for recording a particles metadata for any given time.
    time_begin = time.process_time() # stopwatch to stop the loop once the CPU time runs out

    while (_time < max_it) and (time.process_time() - time_begin <= seconds):
        particles_t_plus_1 = [] # set of particles t+1 seconds ahead (next time point)

        for i in range(N):
            inertia_component = MULT_VEL(particles[i]['velocity'], theta) # (w * v_tk) from paper, inertia component.

            cognitive_vel = ODOT(particles[i]['best-pos'], particles[i]['current-pos']) # (p_k,best) dot (p_k,current) from paper, cognitive component
            cognitive_component = MULT_VEL(cognitive_vel, learning_coefficient_1) # multiply with first learning coefficient

            social_vel = ODOT(best_global_pos, particles[i]['current-pos']) # (g_best) dot (p_k,current) from paper, social component
            social_component = MULT_VEL(social_vel, learning_coefficient_2) # multiply with second learning coefficient

            new_vel = ADD_VEL(ADD_VEL(inertia_component, cognitive_component), social_component) # add all 3 components together
            new_pos = apply_swaps(particles[i]['current-pos'], new_vel) # update position of particle

            new_best = particles[i]['best-pos'] # initialize local best

            # if new position is better than the old best, set new best as new position
            if get_cost(new_pos) < get_cost(particles[i]['best-pos']):
                new_best = new_pos[:]

            # create the particle for the t_plus_1 time point
            particle_t_plus_1 = {
                "current-pos" : new_pos,
                "best-pos"  : new_best,
                "velocity" : new_vel
            }

            particles_t_plus_1.append(particle_t_plus_1)

        # find the new best global pos
        challenger_best = get_best_global(particles_t_plus_1)
        if get_cost(challenger_best) < get_cost(best_global_pos):
            best_global_pos = challenger_best[:]


        two_opt_single_move(best_global_pos) # slightly improve the best global by performing a single improving swap
        # Note: even without the above function applied, the tours produced consistently beat the basic algorithm with local searching disabled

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
    return particle_swarm(max_it, swarm_size, theta, learning_coefficient_1, learning_coefficient_2, seconds)
