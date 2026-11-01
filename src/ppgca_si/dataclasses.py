from dataclasses import dataclass
import numpy as np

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
    name: str
    problem_type: str
    n_cities: int
    n_items: int
    max_weight: float
    min_speed: float
    max_speed: float
    renting_ratio: float
    cities: list[City]
    items: list[Item]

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
    city_order: list[int]
    packing_plan: list[bool] # Which items are picked up during travel
    travel_time: float = None
    items_value: float = None
    items_weight: float = None

    def __str__(self):
        return (
            f"city_order={self.city_order}\n"
            f"packing_plan={self.packing_plan}\n"
            f"travel_time={self.travel_time}\n"
            f"items_value={self.items_value}\n"
            f"items_weight={self.items_weight}"
        )
