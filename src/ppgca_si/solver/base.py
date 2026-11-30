from dataclasses import dataclass
import random

from copy import copy

import numpy as np

from src.ppgca_si.utils import get_k, get_neighbor_distances, get_pareto_fronts, get_random_solution, remove_duplicate_solutions, remove_duplicate_objective_values
from src.ppgca_si.dataclasses import City, Instance, Solution
import math
from pymoo.indicators.hv import Hypervolume

class Solver:
    def __init__(
            self,
            instance: Instance,
            population_size: int = 10,
            generations: int = 10,
            mutation_rate: float = 0.01,
            crossover_rate: float = 1.0,
            tournament_size: int = 2,
            track_convergence: bool = False
    ):
        self.instance = instance
        
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.tournament_size = tournament_size

        self.max_speed = self.instance.max_speed
        self.min_speed = self.instance.min_speed
        self.renting_ratio = self.instance.renting_ratio
        self.max_weight = self.instance.max_weight
        
        self.items = self.instance.items
        
        self.city_distances = self._get_city_distances()
        self.city_item_indexes = self._get_city_items()
        self.item_weights = self._get_item_weights()
        
        self.max_possible_value = self._get_max_possible_value()
        self.max_possible_travel_time = self._get_max_possible_travel_time()
        self.max_possible_weight = self._get_max_possible_weight()

        self.track_convergence = track_convergence
        self.hypervolumes = [] 

    def optimize(self):
        '''
        Optimize instance, returning the found pareto front on the last generation
        '''

        #generate initial population
        population = self.generate_initial_population()
        for _ in range(self.generations):
            # Evaluate fitness of each solution in the population
            self.set_population_objective_values(population)
            
            # Select parents for the next generation
            parents = self.tournament_parent_selection(population)
            
            # Generate offspring through crossover and mutation
            offspring = self.generate_offspring(parents)
            
            # Replace the old population with the new one
            population = offspring
        # Return the most pareto dominant solution
        self.set_population_objective_values(population)
        pareto_fronts = get_pareto_fronts(population)
        if pareto_fronts:
            return remove_duplicate_solutions(pareto_fronts[0])
        return []


    def generate_offspring(self, parents: list[Solution]):
        offspring = []
        random.shuffle(parents)
        for i in range(0, len(parents), 2):
            parent1 = parents[i]
            parent2 = parents[i + 1]
            child1, child2 = self.crossover(parent1, parent2)
            self.mutate(child1)
            self.mutate(child2)
            offspring.append(child1)
            offspring.append(child2)
        return offspring

    # def mutate(self, solution: Solution):
    #     # Mutate city order (using swap mutation)
    #     if random.random() < self.mutation_rate:
    #         idx1, idx2 = random.sample(range(len(solution.city_order)), 2)
    #         solution.city_order[idx1], solution.city_order[idx2] = solution.city_order[idx2], solution.city_order[idx1]

    #     # Mutate packing plan (using bit flip mutation)
    #     for i in range(len(solution.packing_plan)):
    #         if random.random() < self.mutation_rate:
    #             solution.packing_plan[i] = 1 - solution.packing_plan[i]  # Flip the bit

    def mutate(self, solution: Solution):
        # Mutate city order (using swap mutation)
        if random.random() < self.mutation_rate:
            idx1, idx2 = random.sample(range(len(solution.city_order)), 2)
            solution.city_order[[idx1, idx2]] = solution.city_order[[idx2, idx1]]
            # solution.city_order[idx1], solution.city_order[idx2] = solution.city_order[idx2], solution.city_order[idx1]

        # Mutate packing plan (using bit flip mutation)
        mask = np.random.random(len(solution.packing_plan)) < self.mutation_rate
        solution.packing_plan[mask] = 1 - solution.packing_plan[mask] # Flip all bits according to mask

    def crossover(self, parent1: Solution, parent2: Solution):
        # NOTE crossover using numpy optimization
        if random.random() >= self.crossover_rate:
            return copy(parent1), copy(parent2)
        
        # Crossover for city order (using Order Crossover, which preserves the relative order of cities)
        size = parent1.city_order.size
        start, end = sorted(random.sample(range(size), 2))
        child1_city_order = np.full(size, -1, dtype=int)
        child2_city_order = np.full(size, -1, dtype=int)

        # Copy the slice from parent1 to child1 and from parent2 to child2
        child1_city_order[start:end] = parent1.city_order[start:end]
        child2_city_order[start:end] = parent2.city_order[start:end]

        # Fill the remaining positions with the cities from the other parent
        self._fill_child(child1_city_order, parent2.city_order, end, size)
        self._fill_child(child2_city_order, parent1.city_order, end, size)

        size = len(parent1.packing_plan)
        # Uniform Crossover for packing plan
        mask1 = np.random.random(parent1.packing_plan.size) < 0.5
        mask2 = np.random.random(parent2.packing_plan.size) < 0.5

        child1_packing_plan = np.where(mask1, parent1.packing_plan, parent2.packing_plan)
        child2_packing_plan = np.where(mask2, parent2.packing_plan, parent1.packing_plan)
        return Solution(child1_city_order.copy(), child1_packing_plan.copy()), Solution(child2_city_order.copy(), child2_packing_plan.copy())



    def _fill_child(self, child, parent_order, end, size):
        # Identify cities already present in the child
        present = child[child != -1]

        # Select cities from parent that are not already present
        remaining = parent_order[~np.isin(parent_order, present)]

        # Determine positions to fill, starting at end and wrapping around
        positions = np.concatenate((
            np.arange(end, size),
            np.arange(0, end)
        ))

        empty_positions = positions[child[positions] == -1]

        child[empty_positions] = remaining

    def tournament_parent_selection(self, population):
        # Select parents based on fitness, using tournament selection
        tournament_size = self.tournament_size
        parents = []
        for _ in range(self.population_size):
            tournament = random.sample(population, tournament_size)
            pareto_rankings = get_pareto_fronts(tournament)
            # No solutions are feasible
            if not pareto_rankings:
                less_bad_solution = min(tournament, key=lambda s: s.normalized_items_weight)
                parents.append(less_bad_solution)
                continue
            
            best_front = pareto_rankings[0]
            
            # Get the singular solution on the best front
            if len(best_front) == 1:
                parents.append(best_front[0])
                continue
            
            # If best front has more than one solution, select one of the best solutions
            parents.append(random.choice(best_front))
        return parents


    def generate_initial_population(self):
        population = []
        for _ in range(self.population_size):
            solution = get_random_solution(self.instance)
            population.append(solution)
        return population

    def set_population_objective_values(self, population: list[Solution]):
        for solution in population:
            self.set_objective_values(solution)

    def set_objective_values(self, solution: Solution):
        self.set_items_value_and_weight(solution)
        self.set_travel_time(solution)
        self.set_feasibility(solution)

    def _city_distance(self, city_1_index: int, city_2_index: int):
        return self.city_distances[tuple(sorted((city_1_index, city_2_index)))]

    def set_feasibility(self, solution: Solution):
        solution.feasible = solution.normalized_items_weight <= 1.0

    def set_items_value_and_weight(self, solution: Solution) -> None:
        total_value = 0.0
        total_weight = 0.0
        for item in self.items:
            if solution.packing_plan[item.index-1]:
                total_value += item.value
                total_weight += item.weight
        solution.items_value = total_value
        solution.items_weight = total_weight

        solution.normalized_items_value = total_value/self.max_possible_value
        solution.normalized_items_weight = total_weight/self.max_weight

    # def set_travel_time(self, solution: Solution) -> None:
    #     current_city_index = 1
    #     current_weight = 0
    #     current_speed = self.instance.max_speed # Knapsack starts empty
    #     total_travel_time = 0
    #     for next_city_index in solution.city_order:
    #         # Add travel time from current city to next city
    #         total_travel_time += (self._city_distance(current_city_index, next_city_index))/current_speed

    #         # Update current city
    #         current_city_index = next_city_index

    #         # Picks up items on current city and update weight and speed
    #         current_city_item_indexes = self.city_item_indexes[current_city_index]
            
    #         picked_items = [self.items[index-1] for index in current_city_item_indexes if solution.packing_plan[index-1]]
    #         current_weight += sum([item.weight for item in picked_items]) # We are unintentionally ignoring max weight being exceeded, this also makes the speed not be consistent
    #         current_speed = max(self.max_speed - current_weight*((self.max_speed-self.min_speed)/self.max_weight), self.min_speed) 

    #     # Go back to starting city 
    #     total_travel_time += (self._city_distance(current_city_index, 1))/current_speed

    #     solution.travel_time = total_travel_time
    #     solution.normalized_travel_time = total_travel_time/self.max_possible_travel_time

    # @profile
    def set_travel_time(self, solution: Solution) -> None:
        # Optimized to use np.arrays
        current_city_index = 1
        current_weight = 0.0
        current_speed = self.instance.max_speed # Knapsack starts empty
        total_travel_time = 0.0
        selected_weights = self.item_weights * solution.packing_plan
        for next_city_index in solution.city_order:
            # Add travel time from current city to next city
            total_travel_time += (self._city_distance(current_city_index, next_city_index))/current_speed

            # Update current city
            current_city_index = next_city_index

            # Picks up items on current city and update weight and speed
            indexes = self.city_item_indexes[current_city_index-1]
            
            current_weight += selected_weights[indexes].sum()
            current_speed = max(self.max_speed - current_weight*((self.max_speed-self.min_speed)/self.max_weight), self.min_speed) 

        # Go back to starting city 
        total_travel_time += (self._city_distance(current_city_index, 1))/current_speed

        solution.travel_time = total_travel_time
        solution.normalized_travel_time = total_travel_time/self.max_possible_travel_time


    def get_generation_hypervolume(self, population: list[Solution]):
        if not self.track_convergence:
            return
        reference_point = np.array([1.0, 1.0])
        indicator = Hypervolume(ref_point=reference_point)
        
        generation_points = np.array([
            # Unfeasible solutions are always considered domimated
            [s.normalized_travel_time, (1.0-s.normalized_items_value)] if s.feasible else [1.0, 1.0]
            for s in population
        ])
        self.hypervolumes.append(indicator(np.array(generation_points)))

    def _get_max_possible_value(self):
        # Non-realistic scenario where we collect all items
        return sum([item.value for item in self.items])

    def _get_max_possible_travel_time(self):
        # Non-realistic scenario where we travel the greatest distance n times at the slowest speed
        greatest_distance = max(self.city_distances.values())
        return greatest_distance * self.instance.n_cities * (1/self.min_speed)

    def _get_max_possible_weight(self):
        # Non-realistic scenario where we carry all items
        return sum([item.weight for item in self.items])

    def _get_city_distances(self):
        city_distances = dict()
        for i, city_1 in enumerate(self.instance.cities):
            for city_2 in self.instance.cities[i+1:]:
                city_distances[(city_1.index, city_2.index)] = math.dist((city_1.x, city_1.y), (city_1.x, city_2.y))
        return city_distances

    def _get_city_items(self):
        city_item_indexes = dict()
        for item in self.instance.items:
            if (item.city_index-1) not in city_item_indexes:
                city_item_indexes[item.city_index-1] = []
            city_item_indexes[item.city_index-1].append(item.index-1)
        for key, value in city_item_indexes.items():
            city_item_indexes[key] = np.array(value)
        return city_item_indexes

    def _get_item_weights(self):
        return np.array([item.weight for item in self.items])