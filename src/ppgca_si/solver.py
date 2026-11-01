from dataclasses import dataclass

from src.ppgca_si.dataclasses import City, Instance, Solution
import math



class Solver:
    def __init__(self, instance: Instance):
        self.instance = instance
        self.max_speed = self.instance.max_speed
        self.min_speed = self.instance.min_speed
        self.renting_ratio = self.instance.renting_ratio
        self.max_weight = self.instance.max_weight
        self.items = self.instance.items
        self.max_possible_value = self._get_max_possible_value()
        self.max_possible_travel_time = self._get_max_possible_travel_time()
        self.city_distances = self._get_city_distances()
        self.city_item_indexes = self._get_city_items()


    def set_fitness(self, solution: Solution):
        # TODO probably use normalization here
        # value/max_possible_value
        # travel_time/max_possible_travel_time
        self.set_items_value_and_weight(solution)
        self.set_travel_time(solution)

    def distance(self, city_1_index: int, city_2_index: int):
        return self.city_distances[tuple(sorted((city_1_index, city_2_index)))]

    def set_items_value_and_weight(self, solution: Solution) -> None:
        total_value = 0.0
        total_weight = 0.0
        for item in self.items:
            if solution.packing_plan[item.index-1]:
                total_value += item.value
                total_weight += item.weight
        solution.items_value = total_value
        solution.items_weight = total_weight

    def set_travel_time(self, solution: Solution) -> None:
        # TODO maybe penalize weight exceeding max_weight, if we want a soft restriction
        # TODO currently not using renting ratio. Is it relevant?
        current_city_index = 1
        current_weight = 0
        current_speed = self.instance.max_speed # Knapsack starts empty
        total_travel_time = 0
        for next_city_index in solution.city_order:
            # Add travel time from current city to next city
            total_travel_time += (self.distance(current_city_index, next_city_index))/current_speed

            # Update current city
            current_city_index = next_city_index

            # Picks up items on current city and update weight and speed
            current_city_item_indexes = self.city_item_indexes[current_city_index]
            picked_items = [self.items[index-1] for index in current_city_item_indexes if solution.packing_plan[index-1]]
            current_weight += sum([item.weight for item in picked_items]) # We are unintentionally ignoring max weight being exceeded
            current_speed = self.max_speed - current_weight*((self.max_speed-self.min_speed)/self.max_weight) 

        # Go back to starting city 
        total_travel_time += (self.distance(current_city_index, 1))/current_speed

        solution.travel_time = total_travel_time

    def _get_max_possible_value(self):
        # Collecting all items (which isn't even possible)
        return sum([item.value for item in self.items])

    def _get_max_possible_travel_time(self):
        # TODO how do I do this?
        raise NotImplementedError()

    def _get_city_distances(self):
        city_distances = dict()
        for i, city_1 in enumerate(self.instance.cities):
            for city_2 in self.instance.cities[i+1:]:
                city_distances[(city_1.index, city_2.index)] = math.dist((city_1.x, city_1.y), (city_1.x, city_2.y))
        return city_distances

    def _get_city_items(self):
        city_item_indexes = dict()
        for item in self.instance.items:
            if item.city_index not in city_item_indexes:
                city_item_indexes[item.city_index] = []
            city_item_indexes[item.city_index].append(item.index)
        return city_item_indexes