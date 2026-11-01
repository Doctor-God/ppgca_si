import argparse

from src.ppgca_si.solution import get_random_solution
from src.ppgca_si.dataclasses import Solution
from src.ppgca_si.parse import InstanceParser
from src.ppgca_si.solver import Solver

filename = 'example.ttp'


def main():
    # parser = argparse.ArgumentParser()
    # parser.add_argument("filename", type=str, help="File containing the instance input")

    # args = parser.parse_args()
    # filename = 'eil51_n500_uncorr-similar-weights_01.ttp'

    instance = InstanceParser(filename).parse()
    solver = Solver(instance)

    solution = Solution(
        city_order=[2,4,3],
        packing_plan=[0, 1, 1, 0, 0, 0]
    )
    solution = get_random_solution(instance)
    solver.set_fitness(solution)

    print(solution)


if __name__ == "__main__":
    main()