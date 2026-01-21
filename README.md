# Graph Coloring — Algorithm Comparison Framework

This repo is a small framework for **generating graph-coloring benchmark instances**, running multiple **graph coloring algorithms**, and **plotting** results.

It contains:
- C++ implementations of several coloring algorithms (`greedy`, `dsatur`, `welsh-powell`, `rlf`, `genetic`, plus `brute_force` for tiny graphs)
- Python scripts to generate test instances in `tests/`
- A runner script (`run_tests.sh`) that executes algorithms on the prepared test sets
- Utilities to summarize results and a plotting script (`plot.py`) for quick graphs

## Repo layout (high level)

- `*.cpp` — algorithm implementations
- `Makefile` — build + common workflows
- `tests/` — generated graph instances (`.in`)
- `outputs/` — algorithm outputs (`.out`), one subfolder per algorithm
- `refs/` — reference chromatic numbers (`.ref`) for some test sets
- `time.csv` — timing + metrics log used by `plot.py`
- `plot.py` — plots metrics vs number of nodes

## Build

### Requirements
- Linux/macOS
- `g++` (C++11)
- `gcc`
- Python 3

### Compile everything

```bash
make
```

This produces these executables:
- `brute_force_coloring`
- `greedy_coloring`
- `dsatur_coloring`
- `welshpowell_coloring`
- `rlf_coloring`
- `genetic_coloring`
- `count_results`

## Generate test graphs

The Makefile has a convenience target that runs all generator scripts:

```bash
make generate_tests
```

This populates `tests/` with multiple families. The typical “bucket” files are:
- `*_tests_1_9.in`
- `*_tests_10_199.in`
- `*_tests_200_499.in`
- `*_tests_500_999.in`

and some special single-file families like:
- `mycielski_tests.in`
- `kneser_tests.in`

### Run a single generator

Example:

```bash
python3 generate_random_tests.py
```

## (Optional) Generate reference solutions

Reference files live in `refs/` and are used for checking correctness (for some graph families).

```bash
python3 generate_refs.py
```

Notes:
- `generate_refs.py` expects `./brute_force_coloring` to exist.
- Small graphs (≤ 9 vertices) are solved optimally via brute force.
- Some families use known formulas (e.g., **Kneser** graphs have a closed-form chromatic number).

## Run algorithms on all tests

The main workflow is:

```bash
make run
```

This calls `run_tests.sh`, which:
- runs brute force only on feasible small test files
- runs greedy/DSATUR/Welsh-Powell/RLF on most test files
- runs the genetic algorithm on a smaller subset (to keep runtime reasonable)

Outputs go into subfolders of `outputs/`, e.g.:
- `outputs/greedy_coloring/*.out`
- `outputs/dsatur_coloring/*.out`

## Count / summarize results

There is a small utility binary you can run:

```bash
make count
```

This runs `./count_results` and writes summary files like `algorithm_results` / `algorithm_comparison` (depending on your current workflow).

## Plotting

`plot.py` reads `time.csv` and plots a metric vs number of nodes.

### Requirements

Python packages:
- `numpy`
- `pandas`
- `matplotlib`

If they’re missing on your machine, install them however you prefer (venv/conda/system packages).

### Single series plot

```bash
python3 plot.py single Greedy planar --metric time_ms
```

You can also plot chromatic numbers:

```bash
python3 plot.py single DSATUR kneser --metric chromatic
```

When `--metric chromatic` is used, the script prints extra summary info in the terminal (mean ± std). For Kneser graphs, it also plots the baseline χ curve.

### Compare multiple series on one image

```bash
python3 plot.py compare \
  --series Greedy:planar \
  --series DSATUR:planar \
  --metric time_ms
```

Optional overlays:
- `--quad` quadratic fit (time only)
- `--n2` scaled $O(n^2)$ reference curve (time only)

## Input / output file format

Each `.in` test file is a concatenation of graphs.

For each graph:
1. A line containing `n` (number of vertices)
2. Then `n` lines, each an adjacency list for vertex `i` as space-separated neighbor indices.

Algorithm outputs are written as `.out` files inside `outputs/<algorithm>/`.

## Common troubleshooting

- **"binary not found"** when running `run_tests.sh` → run `make` first.
- **Plotting fails** with missing Python modules → install `numpy`, `pandas`, `matplotlib`.
- **Very slow runs** → large test files + exact algorithms (brute force) can be expensive; the runner already restricts brute force to small graphs.

## Useful one-liners

Run Welsh-Powell, Greedy, and DSATUR on all *raw/random* buckets:

```bash
./welshpowell_coloring ./tests/raw_tests_1_9.in ./outputs/welshpowell_coloring/raw_tests_1_9.out && ./welshpowell_coloring ./tests/raw_tests_10_199.in ./outputs/welshpowell_coloring/raw_tests_10_199.out && ./welshpowell_coloring ./tests/raw_tests_200_499.in ./outputs/welshpowell_coloring/raw_tests_200_499.out && ./welshpowell_coloring ./tests/raw_tests_500_999.in ./outputs/welshpowell_coloring/raw_tests_500_999.out && ./greedy_coloring ./tests/raw_tests_1_9.in ./outputs/greedy_coloring/raw_tests_1_9.out && ./greedy_coloring ./tests/raw_tests_10_199.in ./outputs/greedy_coloring/raw_tests_10_199.out && ./greedy_coloring ./tests/raw_tests_200_499.in ./outputs/greedy_coloring/raw_tests_200_499.out && ./greedy_coloring ./tests/raw_tests_500_999.in ./outputs/greedy_coloring/raw_tests_500_999.out && ./dsatur_coloring ./tests/raw_tests_1_9.in ./outputs/dsatur_coloring/raw_tests_1_9.out && ./dsatur_coloring ./tests/raw_tests_10_199.in ./outputs/dsatur_coloring/raw_tests_10_199.out && ./dsatur_coloring ./tests/raw_tests_200_499.in ./outputs/dsatur_coloring/raw_tests_200_499.out && ./dsatur_coloring ./tests/raw_tests_500_999.in ./outputs/dsatur_coloring/raw_tests_500_999.out
```
