# lidar-tower-check

Checks whether a registered radio tower shows up in free USGS lidar.

The FCC keeps a public list of antenna towers with a location and a height. The USGS has
airborne lidar for most of the country. This takes one tower, downloads only the
60 m square of lidar around it, and looks for returns at about the right height.

```
pip install -r requirements.txt
python -m towercheck KS_Statewide_B10_2018 39.771806 -99.05725 60.9
```

```
7421 lidar points within 30 m
highest return: 60.5 m (registered 60.9 m)
tower found
```

## Results

I ran it on 203 towers in Kansas, 15 to 61 m tall, that were built before the lidar was flown.

![Registered height against highest lidar return](results/kansas.png)

- 133 of 203 were found (65.5%, 95% CI 58.7% to 71.7%).
- When a tower is found, the height is usually right: 106 of the 133 are within 5 m.
- Most misses have nothing tall at that spot at all. Some registered locations are probably
  off, and some towers may be gone, but I can't separate those cases from lidar alone.

The plan was to use this to look for towers missing from aviation charts. I had set 80% as the
minimum detection rate before running it. It didn't get there, so I stopped.

Trees are the other problem. I also checked 179 spots 400 m from a tower with nothing registered
nearby, and 102 of them had something taller than 10 m. A hit on a short tower is weak evidence.

## How it works

The lidar is stored as an octree of small files. `ept.py` walks the tree and skips every branch
outside the window, so one check doesn't need a whole survey tile. `detect.py` estimates the
ground height, then counts returns between half the registered height and 15 m above it. Three
or more counts as a tower.

`results/kansas.csv` has one row per tower. `plot_results.py` redraws the figure from it.
Run the tests with `pytest`.

Data: [USGS 3DEP](https://registry.opendata.aws/usgs-lidar/),
[FCC Antenna Structure Registration](https://www.fcc.gov/wireless/systems-utilities/antenna-structure-registration).
