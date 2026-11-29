"""Correctness tests against exhaustive search."""
import random
import unittest
from collision_detection import brute_force, spatial_hash


class CollisionTests(unittest.TestCase):
    # Use exhaustive search as a reference for the optimized implementation.
    def check(self, points, radius=1):
        expected, baseline_checks = brute_force(points, radius)
        actual, optimized_checks = spatial_hash(points, radius)
        # Require identical sets of unique collision pairs.
        self.assertEqual(expected, actual)
        # Verify that brute force checks every unordered pair exactly once.
        self.assertEqual(baseline_checks, len(points)*(len(points)-1)//2)
        # Verify that spatial hashing never tests more pairs than brute force.
        self.assertLessEqual(optimized_checks, baseline_checks)
        return actual

    def test_empty(self): self.check([])
    def test_single(self): self.check([(0, 0)])
    # Check a collision between particles in neighboring grid cells.
    def test_boundary(self): self.assertEqual(self.check([(0.9, 0), (1.1, 0)]), {(0, 1)})
    # Verify floor-based indexing across the zero-coordinate boundary.
    def test_negative(self): self.assertEqual(self.check([(-0.1, 0), (0.1, 0)]), {(0, 1)})
    # The collision threshold is inclusive.
    def test_exact_radius(self): self.assertEqual(self.check([(0, 0), (1, 0)]), {(0, 1)})
    # Four distinct indices at the same location form six unique pairs.
    def test_duplicates(self): self.assertEqual(len(self.check([(0, 0)]*4)), 6)
    # Check that diagonally adjacent cells are searched as well.
    def test_diagonal(self): self.check([(0.9, 0.9), (1.1, 1.1), (2, 2)])
    # Compare both algorithms on reproducible mixed positive/negative coordinates.
    def test_random(self):
        rng = random.Random(42)
        self.check([(rng.uniform(-10, 10), rng.uniform(-10, 10)) for _ in range(500)])
    # Exercise a crowded cell where pruning provides little benefit.
    def test_dense(self): self.check([(i/1000, 0) for i in range(100)])
    # Both algorithms must reject zero, negative, and NaN radii.
    def test_invalid_radius(self):
        for fn in (brute_force, spatial_hash):
            for radius in (0, -1, float('nan')):
                with self.assertRaises(ValueError): fn([], radius)


if __name__ == '__main__': unittest.main()
