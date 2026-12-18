"""Decide whether a lidar window contains a tower of the registered height."""

import math
from dataclasses import dataclass

import numpy as np

# ASPRS point classes
GROUND = 2
LOW_NOISE = 7

MIN_POINTS = 500  # fewer than this and the window is too sparse to judge
MIN_HITS = 3


@dataclass
class Detection:
    found: bool
    hits: int  # returns in the height range where the tower should be
    top: float  # highest return, metres above ground


def ground_level(z, classes):
    """A low percentile instead of the minimum, so one bad point can't set the ground."""
    ground = z[classes == GROUND]
    if len(ground) >= 10:
        return np.percentile(ground, 5)
    return np.percentile(z, 2)


def detect_tower(z, classes, registered_height):
    """Look for returns between half the registered height and 15 m above it.

    The floor never drops below 10 m, which keeps out cars, fences and low roofs.
    """
    if len(z) < MIN_POINTS:
        raise ValueError(f"only {len(z)} points in the window, need {MIN_POINTS}")
    height = z - ground_level(z, classes)
    usable = classes != LOW_NOISE
    floor = max(10.0, 0.5 * registered_height)
    ceiling = registered_height + 15.0
    hits = int(np.sum(usable & (height >= floor) & (height <= ceiling)))
    top = float(height[usable & (height <= ceiling)].max())
    return Detection(found=hits >= MIN_HITS, hits=hits, top=top)


def wilson_interval(successes, n, z=1.96):
    """95% confidence interval for a proportion. Behaves better than +/- for small n."""
    p = successes / n
    denominator = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return center - margin, center + margin
