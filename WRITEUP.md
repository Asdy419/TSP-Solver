# Write-up

How the enhanced versions differ from the basic ones, and what I tried along the way.

## Genetic algorithm

### Changes to the core algorithm

- **Crossover:** Changed to variation of ordered crossover, OX4 [2] (reports by Kusum show OX4 beating traditional OX). No repair is required as OX4 guarantees unique cities in all child tours. When testing against OX1, his claims showed correct.
- **Selection:** Changed to be tournament styled [1], 3 members are sampled, the most fit members index is returned. Leans towards exploitative approach.
- **Mutation:** 2-Phase operator. Early in run-time, apply a single distinct 2-opt swap (so the GA progressively 2-opts tours through generations rather than running a separate 2-opt loop) which guarantees an improvement. If a tour is two-opt optimal, we perform 3 inverted displacement mutations [2] to try alter the tour drastically without radically altering the cost, reducing the chance it returns to the same local optimum. This approach balances exploitation and exploration.

### Additions to the core algorithm

- **Seeding:** 5% of the initial population is initialized with randomized Nearest-Neighbor tours [2] in hopes of inheriting ideal characteristics. Leans towards exploitation, however low number of NN tours allows for some exploration in randomly generated tours.
- **Elitism:** Keep the best 10 tours produced each generation. Allows for elite parents to continue to the next generation. Leans towards exploitation.

### Experimentation

- **Hyperparameters:** Tuning smaller maps had negligible gains, so I chose a set of hyperparameters which perform well in 55 seconds across all maps for consistency.
- **2-opt operator:** Rong's mutation [3] swaps regardless of it being an improving move, this however performed poorly on the largest map (535 cities). I altered his mutation to guarantee a single improving swap which yielded significantly better performance.
- **Replacement strategy:** selecting the 2 best of 2 parents and 2 children was equal or slightly worse than returning a best child, so I kept the basic approach.

## Particle swarm

### Changes to the core algorithm (operators)

- **ODOT:** New operator for subtracting 2 positions to find a new velocity [4]. Using SUB on tour a and tour b, slide reversed tour b for all configurations, finding the variation (with equal cost) which produces a velocity with minimal cardinality.
- **SUB:** Helper for ODOT [4], records pairs of cities which are different for the same index position for 2 particles.
- **ADD_VEL:** Adds 2 velocities [4], simply takes the union of each particles velocity. (a,b) and (b,a) are separate swaps.
- **MULT_VEL:** Changed to only accept beta values between 0-1. Returns sampled swaps instead of position indexed set [4].
- **Additional:** Positions no longer require an anchor in the first index. Positions can be any permutation of the city set [4]. Social component / velocity is now computed using the global best position rather than the neighbourhood best [4].

### Additions to the core algorithm

- **2-opt operator:** Apply a single improving 2-opt swap on the global best position each iteration. (Note: the enhancements described above still show considerable performance increase compared to the basic even with this local search disabled).

### Experimentation

- Tried to implement attractor and depressor modes [4] described in the paper which allow for more exploration; depressor mode performed extremely poorly for some maps and required personalized hyperparameters for each map, therefore I decided to only use the attractor mode.

## References

- [1] Chun-Wei Tsai, Shih-Pang Tseng, Ming-Chao Chiang, Chu-Sing Yang and Tzung-Pei Hong, "A High-Performance Genetic Algorithm: Using Traveling Salesman Problem as a Case", The Scientific World Journal, 2014. <https://doi.org/10.1155/2014/178621>
- [2] Kusum Deep and Hadush Mebrahtu, "Combined Mutation Operators of Genetic Algorithm for the Travelling Salesman problem", IJCOPI, vol. 2, no. 3, 2011, pp. 1-23.
- [3] Rong Yang, "Solving large travelling salesman problems with small populations", Second International Conference on Genetic Algorithms in Engineering Systems, 1997, pp. 157-162. <https://doi.org/10.1049/cp:19971173>
- [4] Changsheng Zhang, Jigui Sun, Yan Wang and Qingyun Yang, "An Improved Discrete Particle Swarm Optimization Algorithm for TSP", IEEE/WIC/ACM WI-IAT Workshops, 2007, pp. 35-38. <https://doi.org/10.1109/WI-IATW.2007.38>
