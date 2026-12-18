"""Check one tower: python -m towercheck PROJECT LAT LON HEIGHT"""

import argparse
import math

from pyproj import Transformer

from .detect import detect_tower
from .ept import read_window

HALF_WIDTH = 30.0  # metres on the ground

_to_mercator = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)


def check_tower(project, lat, lon, height):
    x, y = _to_mercator.transform(lon, lat)
    # Web Mercator stretches distances by 1/cos(latitude)
    half_width = HALF_WIDTH / math.cos(math.radians(lat))
    z, classes = read_window(project, x, y, half_width)
    return detect_tower(z, classes, height), len(z)


def main():
    parser = argparse.ArgumentParser(prog="towercheck", description=__doc__)
    parser.add_argument("project", help="3DEP project name, e.g. KS_Statewide_B12_2018")
    parser.add_argument("lat", type=float)
    parser.add_argument("lon", type=float)
    parser.add_argument("height", type=float, help="registered height above ground, metres")
    args = parser.parse_args()

    result, n_points = check_tower(args.project, args.lat, args.lon, args.height)
    print(f"{n_points} lidar points within {HALF_WIDTH:.0f} m")
    print(f"highest return: {result.top:.1f} m (registered {args.height:.1f} m)")
    print("tower found" if result.found else "no tower at this height")


if __name__ == "__main__":
    main()
