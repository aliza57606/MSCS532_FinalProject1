# HPC Spatial Hashing Optimization

A Python prototype inspired by the OpenFOAM unnecessary-traversal example in *An Empirical Study of High Performance Computing (HPC) Performance Bugs* (2023): https://foyzulhassan.github.io/files/MSR23_HPC.pdf.

## Setup and execution

Requires Python 3.9+.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m unittest -v
python3 benchmark.py
```

The benchmark writes CSV, environment information and two PNG charts to `results/`. To capture console output as well, run `python3 benchmark.py | tee results/benchmark_output.txt` and `python3 -m unittest -v 2>&1 | tee results/test_output.txt`.

## Design

Both algorithms return identical sets of unordered index pairs whose Euclidean separation is at most the specified positive radius, plus the number of candidate distance checks. Coordinates are assumed finite and reasonably scaled. The baseline enumerates every pair. The optimized version maps coordinates to radius-sized cells using a dictionary, examines the current and eight adjacent cells, and inserts each particle after checking it to avoid duplicate pairs.

Expected running time is O(n + C) for spatial hashing, where C is the number of candidate checks, assuming expected constant-time dictionary operations. Under bounded local occupancy this is O(n); in a dense cluster it is O(n²). Additional grid storage is O(n). Both algorithms store O(K) output pairs, which may itself be quadratic.

## Method and findings

Uniform inputs use a square of area n with fixed radius 1, seed 42 and three repetitions (median). Dense inputs use a square of side 0.5. Generation and plotting are excluded from timings; collision collection and comparison counting are included. Both algorithms use squared distances. Each workload verifies equality of collision sets. The initial Linux run achieved 201.53x speedup at 10,000 uniform particles (49,995,000 vs 44,795 checks). Dense inputs eliminated no checks. Runtime values depend on machine, allocation behavior and execution order; the benchmark uses a fixed algorithm order and does not claim a parallel HPC speedup.

## Files

- `collision_detection.py`: baseline and optimized algorithms
- `test_collision.py`: ten unit tests
- `benchmark.py`: reproducible timing and chart generation
- `results/`: actual initial Linux test output, benchmark data and charts

The prototype is a simplified 2-D proximity search, not a full OpenFOAM simulation.
# MSCS532_FinalProject1
