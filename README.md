# TSP-Solver

Four solvers for the travelling salesman problem: find the shortest round trip that visits every city once. Plain Python, nothing to install.

| File | Method |
|---|---|
| `genetic_basic.py` | Genetic algorithm with roulette selection, one-point crossover with repair, and swap mutation |
| `genetic_enhanced.py` | Genetic algorithm with nearest neighbour seeding, tournament selection, OX4 crossover, 2-opt mutation and elitism |
| `swarm_basic.py` | Discrete particle swarm where a velocity is a list of neighbouring swaps |
| `swarm_enhanced.py` | Discrete particle swarm with new velocity operators, a global best and a 2-opt step |

[WRITEUP.md](WRITEUP.md) explains what the enhanced versions change, what was tried and dropped, and which papers the ideas came from.

## Running

Needs Python 3.8 or newer.

```bash
python run.py genetic_enhanced --cities 100 --seconds 20 --seed 1
```

This scatters 100 cities over a 1000 x 1000 square, searches for 20 seconds of CPU time, then prints the best tour and its length. The same seed gives the same map.

To use your own distances, call a solver directly:

```python
from genetic_enhanced import solve

distances = [
    [0, 4, 7, 3],
    [4, 0, 2, 6],
    [7, 2, 0, 5],
    [3, 6, 5, 0],
]
tour, length = solve(distances, seconds=5)
```

## Results

Average tour length over three random maps, 20 seconds each. Shorter is better.

| Solver | 50 cities | 200 cities |
|---|---|---|
| `genetic_enhanced.py` | 5,972 | 11,193 |
| `swarm_enhanced.py` | 6,338 | 67,885 |
| `genetic_basic.py` | 7,330 | 61,353 |
| `swarm_basic.py` | 22,342 | 98,838 |

These use seeds 1, 2 and 3. The search stops on a timer, so your numbers will differ a little.
