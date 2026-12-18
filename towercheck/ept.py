"""Read small windows out of the USGS 3DEP lidar archive.

The archive is stored as Entwine Point Tiles: an octree where every node is its own
.laz file. To look at one tower we only need the nodes that touch a 60 m square, so
we walk the tree and skip every branch that falls outside it.
"""

import functools
import io

import laspy
import numpy as np
import requests

BASE_URL = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public"
_session = requests.Session()


def _get(path):
    response = _session.get(f"{BASE_URL}/{path}", timeout=60)
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response


@functools.cache
def project_bounds(project):
    """(xmin, ymin, zmin, xmax, ymax, zmax) of a lidar project in Web Mercator."""
    response = _get(f"{project}/ept.json")
    if response is None:
        raise ValueError(f"no lidar project called {project!r}")
    return response.json()["bounds"]


@functools.cache
def load_hierarchy(project, key):
    response = _get(f"{project}/ept-hierarchy/{key}.json")
    return response.json() if response is not None else {}


def nodes_in_window(bounds, window, get_hierarchy):
    """Yield the key of every non-empty octree node that touches the window.

    get_hierarchy(key) returns {node key: point count}. A count of -1 means that the
    branch continues in a separate hierarchy file.
    """
    xmin, ymin, xmax, ymax = window
    counts = dict(get_hierarchy("0-0-0-0"))
    stack = [(0, 0, 0, 0)]
    while stack:
        depth, x, y, z = stack.pop()
        key = f"{depth}-{x}-{y}-{z}"
        if key not in counts:
            continue

        size = (bounds[3] - bounds[0]) / 2**depth
        left = bounds[0] + x * size
        bottom = bounds[1] + y * size
        if left > xmax or left + size < xmin or bottom > ymax or bottom + size < ymin:
            continue

        if counts[key] == -1:
            counts.update(get_hierarchy(key))
        if counts[key] > 0:
            yield key
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    stack.append((depth + 1, 2 * x + dx, 2 * y + dy, 2 * z + dz))


def read_window(project, x, y, half_width):
    """Return (z, classification) for all points within half_width of (x, y)."""
    window = (x - half_width, y - half_width, x + half_width, y + half_width)
    heights, classes = [], []
    keys = nodes_in_window(
        project_bounds(project), window, lambda key: load_hierarchy(project, key)
    )
    for key in keys:
        response = _get(f"{project}/ept-data/{key}.laz")
        if response is None:
            continue
        points = laspy.read(io.BytesIO(response.content))
        px, py = np.asarray(points.x), np.asarray(points.y)
        inside = (px >= window[0]) & (px <= window[2]) & (py >= window[1]) & (py <= window[3])
        heights.append(np.asarray(points.z)[inside])
        classes.append(np.asarray(points.classification)[inside])
    if not heights:
        return np.zeros(0), np.zeros(0, dtype=int)
    return np.concatenate(heights), np.concatenate(classes)
