from src.ppgca_si.dataclasses import Instance, Solution
import random


def get_random_solution(instance: Instance) -> Solution:
    city_order = list(range(2, instance.n_cities+1))
    random.shuffle(city_order)
    packing_plan = random.choices([0, 1], k=instance.n_items)
    return Solution(city_order, packing_plan)