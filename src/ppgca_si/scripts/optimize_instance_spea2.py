import argparse

from ppgca_si.utils import get_random_solution
from src.ppgca_si.dataclasses import Solution
from src.ppgca_si.parse import InstanceParser
from src.ppgca_si.solver.spea2 import SPEA2Solver
import time
import csv
    # start_time = time.perf_counter()
    # solutions = solver.optimize()
    # end_time = time.perf_counter()
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filename", type=str, help="File containing the instance input")
    parser.add_argument("executions", type=int, help="Number of times the solver wil be executed")
    parser.add_argument(
        "-g", "--generations",
        type=int, 
        default=100, 
        help="Size of the population (default: 100)."
    )
    parser.add_argument(
        "-p", "--population_size",
        type=int, 
        default=100, 
        help="Size of the population (default: 100)."
    )
    parser.add_argument(
        "-a", "--archive_size", 
        type=int, 
        default=50, 
        help="Size of the archive (default: 50)."
    )

    parser.add_argument(
        "-c", "--crossover_rate", 
        type=float, 
        default=1.0, 
        help="Crossover rate (default: 1.0)."
    )

    parser.add_argument(
        "-m", "--mutation_rate", 
        type=float, 
        default=0.01, 
        help="Mutation rate (default: 0.01)."
    )

    parser.add_argument(
        "-t", "--tournament_size", 
        type=int, 
        default=2, 
        help="Tournament size (default: 2)."
    )

    parser.add_argument(
        "--track_convergence", 
        action="store_true", 
        help="If converge is tracked and exported to a csv file"
    )

    parser.add_argument(
        "-o", "--out", 
        type=str, 
        help="Output file name, which will be prefixed with 'solutions' and 'generations' and sufixed with '.csv'"
    )


    args = parser.parse_args()

    instance = InstanceParser(args.filename).parse()

    input_filename =instance.input_filename.split(".")[0].split("/")[1]

    with open(f"out/solutions_{input_filename}.csv", "w") as result_f:
        header = [
            "execution",
            "travel_time",
            "items_value",
            "weight",
            "weight_percentage",
            "fitness",
            "feasible",
            "city_order",
            "packing_plan"
        ]
        result_writer = csv.DictWriter(result_f, fieldnames=header, delimiter=";")
        result_writer.writeheader()    
        # Write generations file
        with open(f"out/generations_{input_filename}.csv", "w") as convergence_f:
            header = [
                "execution",
                "generation",
                "hypervolume"
            ]
            convergence_writer = csv.DictWriter(convergence_f, fieldnames=header, delimiter=";")
            convergence_writer.writeheader()
            for i in range(args.executions):
                print(f"Running execution {i+1}")
                solver = SPEA2Solver(
                    instance,
                    generations=args.generations,
                    population_size=args.population_size,
                    archive_size=args.archive_size,
                    crossover_rate=args.crossover_rate,
                    mutation_rate=args.mutation_rate,
                    tournament_size=args.tournament_size,
                    track_convergence=args.track_convergence
                )
                start_time = time.perf_counter()
                solutions, hypervolumes = solver.optimize()
                end_time = time.perf_counter()

                print(f"Execution {i+1} time: {(end_time - start_time):.6f} seconds")

                # Write results file
                for solution in solutions:
                    result_writer.writerow({
                        "execution": i+1,
                        "travel_time": solution.travel_time,
                        "items_value": solution.items_value,
                        "weight": solution.items_weight,
                        "weight_percentage": solution.normalized_items_weight,
                        "fitness": solution.spea_fitness,
                        "feasible": solution.feasible,
                        "city_order": solution.city_order,
                        "packing_plan": solution.packing_plan
                    })

                if not args.track_convergence:
                    continue
                
                for g_number, hypervolume in enumerate(hypervolumes):
                    convergence_writer.writerow({
                        "execution": i+1,
                        "generation": g_number+1,
                        "hypervolume": hypervolume
                    })

        # print(f"Execution time: {(end_time - start_time):.6f} seconds")


if __name__ == "__main__":
    main()