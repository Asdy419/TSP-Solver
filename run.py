"""Run one of the solvers on randomly placed cities.

Example: python run.py genetic_enhanced --cities 100 --seconds 20 --seed 1
"""

import argparse
import importlib
import math
import random

SOLVERS = ["genetic_basic", "genetic_enhanced", "swarm_basic", "swarm_enhanced"]


def random_map(count):
    """Scatter cities over a 1000 x 1000 square and return the distance between every pair."""
    cities = [(random.uniform(0, 1000), random.uniform(0, 1000)) for _ in range(count)]
    return [[round(math.dist(a, b)) for b in cities] for a in cities]


def main():
    parser = argparse.ArgumentParser(description="Run one of the solvers on randomly placed cities.")
    parser.add_argument("solver", choices=SOLVERS)
    parser.add_argument("--cities", type=int, default=50, help="how many cities to place (default 50)")
    parser.add_argument("--seconds", type=float, default=55, help="CPU time to search for (default 55)")
    parser.add_argument("--seed", type=int, help="reuse a number to get the same map again")
    args = parser.parse_args()
    if args.cities < 3:
        parser.error("--cities must be at least 3")

    random.seed(args.seed)
    distances = random_map(args.cities)
    tour, length = importlib.import_module(args.solver).solve(distances, args.seconds)

    if sorted(tour) != list(range(args.cities)):
        raise SystemExit("The solver returned a tour that misses or repeats a city.")
    print("Tour:", " ".join(map(str, tour)))
    print("Length:", length)


if __name__ == "__main__":
    main()
