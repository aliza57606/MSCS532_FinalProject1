"""Compare exhaustive and spatially partitioned 2-D collision detection."""
from collections import defaultdict
from math import floor, isfinite


def brute_force(points, radius):
    """Return unique colliding index pairs and number of distance checks."""
    if not isfinite(radius) or radius <= 0:
        raise ValueError('radius must be positive and finite')
    pairs, checks = set(), 0
    # Compare squared distances against the squared collision threshold.
    limit = radius * radius
    for i, (x, y) in enumerate(points):
        # Start after i to avoid self-comparisons and duplicate pairs.
        for j in range(i + 1, len(points)):
            a, b = points[j]
            checks += 1
            dx, dy = x-a, y-b
            if dx*dx + dy*dy <= limit:
                pairs.add((i, j))
    return pairs, checks


def spatial_hash(points, radius):
    """Use radius-sized cells; examine only previously inserted local points."""
    if not isfinite(radius) or radius <= 0:
        raise ValueError('radius must be positive and finite')
    # Map integer cell coordinates to lists of previously inserted particle indices.
    grid = defaultdict(list)
    pairs, checks = set(), 0
    # Compare squared distances against the squared collision threshold.
    limit = radius * radius
    for i, (x, y) in enumerate(points):
        # Floor, rather than truncation, handles negative coordinates correctly.
        cx, cy = floor(x / radius), floor(y / radius)
        # A collision can cross a cell boundary; inspect all nine local cells.
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                # An unoccupied cell returns an empty iterable without creating a bucket.
                for j in grid.get((cx+ox, cy+oy), ()):
                    a, b = points[j]
                    checks += 1
                    dx, dy = x-a, y-b
                    # Store the earlier index first to match the baseline pair ordering.
                    if dx*dx + dy*dy <= limit:
                        pairs.add((j, i))
        # Insert after checking: each unordered pair is considered at most once.
        grid[(cx, cy)].append(i)
    return pairs, checks
