from src.ppgca_si.dataclasses import Instance, City, Item

class InstanceParser:
    def __init__(self, filename):
        self.filename = filename

    def parse(self) -> Instance:
        name = ""
        problem_type = ""
        n_cities = 0
        n_items = 0
        max_weight = 0.0
        min_speed = 0.0
        max_speed = 0.0
        renting_ratio = .0
        cities = []
        items = []
        with open(self.filename, 'r') as f:
            lines = f.read().split('\n')
            name = lines[0].split(':')[1].strip()
            problem_type = lines[1].split(':')[1].strip()
            n_cities = int(lines[2].split(':')[1].strip())
            n_items = int(lines[3].split(':')[1].strip())
            max_weight = float(lines[4].split(':')[1].strip())
            min_speed = float(lines[5].split(':')[1].strip())
            max_speed = float(lines[6].split(':')[1].strip())
            renting_ratio = float(lines[7].split(':')[1].strip())
            for line in lines[10: 10+n_cities]:
                index, x, y = line.split('\t')
                cities.append(City(index=int(index), x=float(x), y=float(y)))
            for line in lines[10+n_cities+1:10+n_cities+1+n_items]:
                index, value, weight, city_index = line.split('\t')
                items.append(Item(index=int(index), city_index=int(city_index), value=float(value), weight=float(weight)))
        instance = Instance(
            name=name,
            problem_type=problem_type,
            n_cities=n_cities,
            n_items=n_items,
            max_weight=max_weight,
            min_speed=min_speed,
            max_speed=max_speed,
            renting_ratio=renting_ratio,
            cities=cities,
            items=items
        )
        return instance