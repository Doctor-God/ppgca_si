from dataclasses import dataclass, field
import math
import numpy as np
import uuid

@dataclass
class City:
    index: int
    x: float
    y: float

@dataclass
class Item:
    index: int
    city_index: int
    value: float
    weight: float

@dataclass
class Instance:
    input_filename: str
    name: str
    problem_type: str
    n_cities: int
    n_items: int
    max_weight: float
    min_speed: float
    max_speed: float
    renting_ratio: float
    cities: np.array[City]
    items: np.array[Item]

    @property
    def instance_name(self) -> str:
        return f"{self.problem_type}_{self.name}_{self.n_cities}_{self.n_items}"

    def __str__(self):
        cities = "\n".join(f"\t{city.index}: (x={city.x}, y={city.y})" for city in self.cities)
        items = "\n".join(f"\t{item.index}: city={item.city_index}, value={item.value}, weight={item.weight}" for item in self.items)
        return (
            f"name={self.name}\n"
            f"problem_type={self.problem_type}\n"
            f"n_cities={self.n_cities}\n"
            f"n_items={self.n_items}\n"
            f"max_weight={self.max_weight}\n"
            f"min_speed={self.min_speed}\n"
            f"max_speed={self.max_speed}\n"
            f"renting_ratio={self.renting_ratio}\n"
            "cities:\n"
            f"{cities}\n"
            "items:\n"
            f"{items}\n"
        )

@dataclass
class Solution:
    # city_order: list[int]
    # packing_plan: list[bool] # Which items are picked up during travel

    city_order: np.array[int]
    packing_plan: np.array[bool] # Which items are picked up during travel
    
    travel_time: float = None
    items_value: float = None
    items_weight: float = None

    normalized_travel_time: float = None
    normalized_items_value: float = None
    normalized_items_weight: float = None

    strength: int = None
    spea_fitness: int = None
    dominator_solutions: list['Solution'] = field(default_factory=list) # Other solutions which dominate this one

    feasible: bool = None # Whether the solution is feasible (i.e., does not exceed max weight)

    def __eq__(self, other: 'Solution') -> bool:
        return np.all(self.city_order == other.city_order) and np.all(self.packing_plan == other.packing_plan)

    def __hash__(self):
        # Explicitly hash based on the memory address
        return id(self)

    def dominates(self, other: 'Solution', partial_domination: bool = False) -> bool:
        """
        Check if this solution dominates another solution.
        A solution A dominates solution B if:
        - A is no worse than B in all objectives, and
        - A is strictly better than B in at least one objective.
        Aditionally:
        - If A is feasible and B is not, A dominates
        - If both are unfeasible, A dominates if its weight is closer to the limit than B
        """
        if self.travel_time is None or self.items_value is None:
            raise ValueError("This solution has not been evaluated yet.")
        if other.travel_time is None or other.items_value is None:
            raise ValueError("The other solution has not been evaluated yet.")

        if self.feasible and not other.feasible:
            return True
        if not self.feasible and not other.feasible:
            return self.normalized_items_weight < other.normalized_items_weight

        is_not_worse = (self.travel_time <= other.travel_time and self.items_value >= other.items_value)
        is_better = (self.travel_time < other.travel_time or self.items_value > other.items_value)

        if partial_domination:
            return is_not_worse
        return is_not_worse and is_better

    def objective_distance(self, other: 'Solution') -> float:
        return math.dist((self.travel_time, self.items_value), (other.travel_time, other.items_value))

    def __str__(self):
        return (
            f"city_order={self.city_order}\n"
            f"packing_plan={self.packing_plan}\n"
            f"travel_time={self.travel_time}\n"
            f"items_value={self.items_value}\n"
            f"items_weight={self.items_weight}\n"
            f"normalized_travel_time={self.normalized_travel_time}\n"
            f"normalized_items_value={self.normalized_items_value}\n"
            f"normalized_items_weight={self.normalized_items_weight}\n"
            f"strength={self.strength}\n"
            f"spea_fitness={self.spea_fitness}\n"
            f"feasible={self.feasible}\n"
            
        )

