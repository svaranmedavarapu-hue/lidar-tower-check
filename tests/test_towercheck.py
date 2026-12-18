import csv
from pathlib import Path

import numpy as np
import pytest

from towercheck.detect import detect_tower, ground_level, wilson_interval
from towercheck.ept import nodes_in_window

RESULTS = Path(__file__).parent.parent / "results" / "kansas.csv"


def flat_field(n=600, elevation=400.0):
    return np.full(n, elevation), np.full(n, 2)


def with_returns(heights, point_class=1):
    z, classes = flat_field()
    z = np.append(z, 400.0 + np.array(heights))
    return z, np.append(classes, np.full(len(heights), point_class))


def test_ground_ignores_a_single_low_outlier():
    z, classes = flat_field()
    z[0] = 100.0
    assert ground_level(z, classes) == 400.0


def test_finds_a_tower():
    result = detect_tower(*with_returns([25, 35, 45, 49]), registered_height=50)
    assert result.found
    assert result.hits == 4
    assert result.top == pytest.approx(49)


def test_two_returns_are_not_enough():
    assert not detect_tower(*with_returns([40, 45]), registered_height=50).found


def test_short_trees_do_not_count_as_a_tall_tower():
    assert not detect_tower(*with_returns([12] * 50), registered_height=50).found


def test_noise_points_are_ignored():
    assert not detect_tower(*with_returns([40, 45, 48], point_class=7), registered_height=50).found


def test_sparse_window_is_an_error():
    with pytest.raises(ValueError):
        detect_tower(np.zeros(20), np.full(20, 2), registered_height=50)


def test_tree_walk_only_visits_nodes_in_the_window():
    files = {
        "0-0-0-0": {"0-0-0-0": 10, "1-0-0-0": -1, "1-1-1-0": 10},
        "1-0-0-0": {"1-0-0-0": 5, "2-0-0-0": 7, "2-1-1-0": 7},
    }
    bounds = (0, 0, 0, 100, 100, 100)
    keys = set(nodes_in_window(bounds, (1, 1, 10, 10), files.__getitem__))
    assert keys == {"0-0-0-0", "1-0-0-0", "2-0-0-0"}


def test_wilson_interval():
    low, high = wilson_interval(133, 203)
    assert low == pytest.approx(0.587, abs=0.001)
    assert high == pytest.approx(0.717, abs=0.001)


def test_readme_numbers_match_the_results_file():
    with RESULTS.open() as f:
        rows = list(csv.DictReader(f))
    found = [r for r in rows if r["found"] == "True"]
    errors = [abs(float(r["highest_return_m"]) - float(r["registered_height_m"])) for r in found]
    assert (len(found), len(rows)) == (133, 203)
    assert sum(e <= 5 for e in errors) == 106
