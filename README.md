## Installation

Clone the repository:

```bash
git clone https://github.com/Doctor-God/ppgca_si.git
cd ppgca_si
```

Install the project dependencies using `uv`:

```bash
uv sync
```

## Running SPEA2 on a TTP instance

The script `src/ppgca_si/scripts/optimize_instance_spea2.py` executes SPEA2 on a given TTP instance. It supports multiple independent executions and provides options for configuring the algorithm parameters and tracking convergence.

Before running the script, create an `out/` directory in the repository root, where the execution results will be stored:

```bash
mkdir out
```

### Obtaining benchmark instances

The repository includes an example TTP instance (`example.ttp`). Additional instances can be obtained from the [Traveling Thief Problem benchmark set](https://cs.adelaide.edu.au/~optlog/CEC2014COMP_InstancesNew/), proposed by Polyakovskiy et al. (2014).

### Basic execution

The script accepts two required positional arguments: the path to the TTP instance file and the number of independent executions.

```bash
uv run python src/ppgca_si/scripts/optimize_instance_spea2.py <instance_file> <executions>
```

For example, to execute SPEA2 30 times on an instance:

```bash
uv run python src/ppgca_si/scripts/optimize_instance_spea2.py instances/example.ttp 30
```

**Note:** The current implementation derives the output filename from the instance path using its second path component. Therefore, provide the instance as `folder/filename.ttp` (one directory level below the repository root).

### Configuration parameters

The following optional arguments can be used to configure the algorithm:

| Argument | Description | Default |
|---|---|---:|
| `-g`, `--generations` | Number of generations | 100 |
| `-p`, `--population_size` | Population size | 100 |
| `-a`, `--archive_size` | External archive size | 50 |
| `-c`, `--crossover_rate` | Crossover probability | 1.0 |
| `-m`, `--mutation_rate` | Mutation probability | 0.01 |
| `-t`, `--tournament_size` | Tournament size | 2 |
| `--track_convergence` | Track hypervolume at each generation | Disabled |

For example, to run 30 executions with 1,000 generations, a population of 100 individuals, an archive of 100 solutions, and a tournament size of 3:

```bash
uv run python src/ppgca_si/scripts/optimize_instance_spea2.py \
    instances/example.ttp 30 \
    -g 1000 \
    -p 100 \
    -a 100 \
    -t 3
```

To additionally track convergence throughout the executions, enable the `--track_convergence` flag:

```bash
uv run python src/ppgca_si/scripts/optimize_instance_spea2.py \
    instances/example.ttp 30 \
    -g 1000 \
    -p 100 \
    -a 100 \
    -t 3 \
    --track_convergence
```

Use `--help` to display all available arguments:

```bash
uv run python src/ppgca_si/scripts/optimize_instance_spea2.py --help
```

### Output files

The script generates two CSV files in the `out/` directory:

| File | Description |
|---|---|
| `solutions_<instance>.csv` | Non-dominated solutions obtained in each execution, including their objective values, weight, feasibility, fitness, city tour, and packing plan. |
| `generations_<instance>.csv` | Hypervolume values recorded at each generation, when convergence tracking is enabled. |

Both files use semicolons (`;`) as delimiters.

Each solution record includes the following fields:

- `execution`: Identifier of the independent execution.
- `travel_time`: Total travel time.
- `items_value`: Total collected profit.
- `weight`: Total weight of collected items.
- `weight_percentage`: Normalized knapsack weight.
- `fitness`: SPEA2 fitness value.
- `feasible`: Whether the solution satisfies the knapsack capacity constraint.
- `city_order`: City visiting order.
- `packing_plan`: Item selection representation.

The convergence file contains:

- `execution`: Identifier of the independent execution.
- `generation`: Generation number.
- `hypervolume`: Hypervolume indicator value.