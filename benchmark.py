"""Reproducible benchmark with constant-density and dense workloads."""
import argparse
import csv
import math
import platform
import random
import statistics
import time
from pathlib import Path
from collision_detection import brute_force, spatial_hash


def measure(fn, points, repeats):
    """Time complete calls including construction of the collision results."""
    times = []
    # Repeat the same workload to reduce sensitivity to timing fluctuations.
    for _ in range(repeats):
        start = time.perf_counter()
        pairs, checks = fn(points, 1.0)
        times.append(time.perf_counter() - start)
    # Use the median; the deterministic workload gives identical output each run.
    return statistics.median(times), pairs, checks


def main():
    # Expose benchmark sizes and repeat count as command-line options.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sizes', nargs='+', type=int, default=[500,1000,2000,5000,10000])
    parser.add_argument('--repeats', type=int, default=3)
    args = parser.parse_args()
    if args.repeats < 1 or any(n < 1 for n in args.sizes): parser.error('positive sizes and repeats required')
    # Keep generated artifacts in the project results directory.
    output = Path(__file__).parent / 'results'
    output.mkdir(exist_ok=True)
    print(platform.platform(), '| Python', platform.python_version(), '| median of', args.repeats)
    rows = []
    # Test constant-density scaling and a deliberately crowded worst case.
    for scenario, sizes in [('uniform', args.sizes), ('dense', [500, 1000])]:
        for n in sizes:
            # Reset the seed so both algorithms receive reproducible input.
            rng = random.Random(42)
            # Growing domain keeps uniform density at one point per unit area.
            side = math.sqrt(n) if scenario == 'uniform' else 0.5
            # Generate the shared two-dimensional coordinates outside the timed calls.
            points = [(rng.random()*side, rng.random()*side) for _ in range(n)]
            bt, bp, bc = measure(brute_force, points, args.repeats)
            st, sp, sc = measure(spatial_hash, points, args.repeats)
            # Confirm that pruning candidates does not change the detected collisions.
            assert bp == sp, 'Collision pairs differ'
            # Compute speedup as baseline runtime divided by optimized runtime.
            row = dict(scenario=scenario, particles=n, brute_seconds=bt, hash_seconds=st,
                       brute_checks=bc, hash_checks=sc, collisions=len(bp), speedup=bt/st)
            rows.append(row)
            print(f'{scenario:7} n={n:5} brute={bt:.6f}s hash={st:.6f}s speedup={bt/st:.2f}x checks={bc:,}/{sc:,}', flush=True)
    # Write the complete results table as a CSV file.
    with (output/'benchmark_results.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)
    # Save environment metadata alongside the numerical measurements.
    (output/'environment.txt').write_text(f'{platform.platform()}\nPython {platform.python_version()}\nRepeats: {args.repeats}\nSeed: 42\n')
    # Load plotting tools after all timing measurements are complete.
    import matplotlib.pyplot as plt
    # Plot constant-density results separately from the dense stress cases.
    uniform = [r for r in rows if r['scenario']=='uniform']
    for metric, ylabel, filename in [('seconds','Median runtime (seconds)','execution_time.png'), ('checks','Candidate distance checks','comparison_count.png')]:
        fig, ax = plt.subplots()
        for prefix, label in [('brute','Brute force'),('hash','Spatial hashing')]:
            ax.plot([r['particles'] for r in uniform], [r[prefix+'_'+metric] for r in uniform], 'o-', label=label)
        # Use a logarithmic vertical scale to show large performance differences.
        ax.set(xlabel='Number of particles', ylabel=ylabel, yscale='log', title='Uniform constant-density workload')
        ax.legend(); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(output/filename, dpi=180); plt.close(fig)


if __name__ == '__main__': main()
