from copy import copy, deepcopy
import random

from src.ppgca_si.dataclasses import Instance, Solution
from src.ppgca_si.utils import get_k, get_neighbor_distances, get_pareto_fronts, remove_duplicate_solutions

from .base import Solver

# Strength de uma solução: número de soluções em ambas população e archive que são dominadas por ela
# Fitness de uma solução: é a soma dos strengths das soluções que ela domina

class SPEA2Solver(Solver):
    def __init__(
            self,
            instance: Instance,
            population_size: int = 10,
            generations: int = 10,
            mutation_rate: float = 0.01,
            crossover_rate: float = 1.0,
            tournament_size: int = 2,
            archive_size: int = 10,
            track_convergence: bool = False
    ):
        self.archive_size = archive_size
        super().__init__(
            instance,
            population_size,
            generations,
            mutation_rate,
            crossover_rate,
            tournament_size,
            track_convergence
        )

    def optimize(self):
        #generate initial population
        population = self.generate_initial_population()
        archive = []
    
        for _ in range(self.generations):
            self.set_population_objective_values(population)
            
            self.set_strength_and_spea_fitness(population, archive)

            self.get_generation_hypervolume(population+archive)

            # This updates the archive
            archive = self.environmetal_selection(population, archive)

            # Select parents for the next generation
            parents = self.tournament_parent_selection(population+archive)
            
            # Generate offspring through crossover and mutation
            offspring = self.generate_offspring(parents)
            
            # Replace the old population with the new one
            population = offspring

        # Get final results
        self.set_population_objective_values(population)
        self.get_generation_hypervolume(population+archive)
        pareto_fronts = get_pareto_fronts(population+archive)

        solutions_to_return = [] 
        if pareto_fronts:
            solutions_to_return = remove_duplicate_solutions(pareto_fronts[0])
        if self.track_convergence:
            return solutions_to_return, self.hypervolumes
        return solutions_to_return

    def tournament_parent_selection(self, population) -> list[Solution]:
        # Select parents based on fitness, using tournament selection
        tournament_size = self.tournament_size
        parents = []
        for _ in range(self.population_size):
            tournament = random.sample(population, tournament_size)

            # Sort by best fitness and fesiability
            tournament.sort(key=lambda x: (-x.feasible, x.spea_fitness))
            
            # No solutions are feasible, so get the least infringing one
            if all([not s.feasible for s in tournament]):
                less_bad_solution = min(tournament, key=lambda s: s.normalized_items_weight)
                parents.append(less_bad_solution)
                continue

            # Otherwise, get the best, feasible one
            parents.append(tournament[0])
            
        return parents

    def environmetal_selection(self, population: list[Solution], archive: list[Solution]):
        # TODO this can probably be optimized too, not requiring sort of dominated_solutions
        combined_population = population + archive
        dominated_solutions = []
        next_archive = []
        for solution in combined_population:
            if solution.spea_fitness < 1:
                next_archive.append(copy(solution))
            else:
                dominated_solutions.append(copy(solution))
        archive_size_diff = self.archive_size - len(next_archive)
        if archive_size_diff > 0 :
            dominated_solutions.sort(key=lambda x: x.spea_fitness)
            next_archive.extend(dominated_solutions[:archive_size_diff])
        elif archive_size_diff < 0:
            # TODO this should probably be revised, as it seems kinda iffy
            n_solutions_to_remove = abs(archive_size_diff)
            k = get_k(len(next_archive))
            neighbor_distances = get_neighbor_distances(next_archive)
            kth_distances = sorted([(s, neighbor_distances[s][k]) for s in next_archive], key=lambda x: x[1])
            while n_solutions_to_remove:
                # NOTE article mentions considering "the second smallest distance" in case of distance ties
                # Not sure what that means, so ignoring it for now
                solution_to_remove = kth_distances[0][0]
                next_archive.remove(solution_to_remove)
                neighbor_distances.pop(solution_to_remove)
                kth_distances.pop(0)
                n_solutions_to_remove -= 1

        # Just to make sure implementation is not incorrect, probably remove later
        assert len(next_archive) == self.archive_size
        return next_archive

    def set_strength_and_spea_fitness(self, population: list[Solution], archive: list[Solution]):
        combined_population = population + archive
        # Reset dominator solutions 
        for solution in combined_population:
            solution.dominator_solutions = []
        
        for i, solution in enumerate(combined_population):
            strengh_count = 0
            for other_solution in combined_population[i+1:]:
                if solution.dominates(other_solution):
                    strengh_count += 1
                    other_solution.dominator_solutions.append(solution)
            solution.strength = strengh_count
        for solution in combined_population:
            # This is the raw fitness
            solution.spea_fitness = sum([s.strength for s in solution.dominator_solutions])

        neighbor_distances = get_neighbor_distances(combined_population)
        for solution in combined_population:
            distances = neighbor_distances[solution]
            k = get_k(len(combined_population))
            kth_neighbor = distances[k]
            density = 1/(kth_neighbor + 2)
            solution.spea_fitness += density