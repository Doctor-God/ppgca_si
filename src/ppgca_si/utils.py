import math

import numpy as np

from src.ppgca_si.dataclasses import Instance, Solution
import random


def get_random_solution(instance: Instance) -> Solution:
    city_order = list(range(2, instance.n_cities+1))
    random.shuffle(city_order)
    packing_plan = random.choices([0, 1], k=instance.n_items)
    return Solution(np.array(city_order), np.array(packing_plan))


def remove_duplicate_objective_values(solutions: list[Solution]) -> list[Solution]:
    unique_solutions = []
    seen_objectives = set()

    for solution in solutions:
        objective_tuple = (solution.travel_time, solution.items_value)
        if objective_tuple not in seen_objectives:
            seen_objectives.add(objective_tuple)
            unique_solutions.append(solution)

    return unique_solutions

def remove_duplicate_solutions(solutions: list[Solution]) -> list[Solution]:
    unique_solutions = []
    seen_objective_variables = []

    for solution in solutions:
        variable_tuple = (solution.city_order, solution.packing_plan)
        if not any([np.all(solution.city_order == seen[0]) and np.all(solution.packing_plan == seen[1]) for seen in seen_objective_variables]):
            seen_objective_variables.append(variable_tuple)
            unique_solutions.append(solution)

    return unique_solutions



def get_neighbor_distances(population: list[Solution]):
    objectives = np.array([
        [solution.travel_time, solution.items_value] for solution in population
    ])

    differences = objectives[:, None, :] - objectives[None, :, :]

    distance_matrix = np.linalg.norm(differences, axis=2)

    neighbor_distances = {
        solution: sorted(
            np.concatenate([
                distance_matrix[i, :i],
                distance_matrix[i, i+1:]
            ]).tolist()
        )
        for i, solution in enumerate(population)
    }

    return neighbor_distances

def get_pareto_fronts(population: list[Solution]) -> list[list[Solution]]:
    # Assign Pareto rankings to the provided population
    # Higher ranks come first in the list, i.e., rank 0 is the best front
    pareto_fronts = []
    remaining_solutions = [solution for solution in population if solution.feasible]
    while remaining_solutions:
        current_front = []
        for solution in remaining_solutions:
            if all(not other.dominates(solution) for other in remaining_solutions if other != solution):
                current_front.append(solution)
        pareto_fronts.append(current_front)
        remaining_solutions = [s for s in remaining_solutions if s not in current_front]
    return pareto_fronts


def get_k(population_size):
    return int(math.sqrt(population_size))