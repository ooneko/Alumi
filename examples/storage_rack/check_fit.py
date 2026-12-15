"""Run with uv run --with shapely python examples/storage_rack/check_fit.py."""

from math import isclose
from shapely.affinity import rotate, translate
from shapely.geometry import Polygon
import geometry


def check_fit():
    support = Polygon(geometry.SEAT)
    rail = translate(Polygon(geometry.rail()), xoff=-10)
    assert support.is_valid and rail.is_valid
    for index in range(141):
        # Bring the hook in horizontally, then lower the shelf support about X.
        tilt = geometry.ANGLE * min(1, (140 - index) / 80)
        distance = geometry.GAP * max(0, (60 - index) / 60)
        shape = translate(rotate(support, tilt, origin=(0, 0)), xoff=distance)
        if shape.intersection(rail).area > 1e-8:
            raise ValueError(f"Clip collides with rail at {distance:g} mm, {tilt:g} degrees")
    board = Polygon([(2, -2), (238, -2), (238, 10), (2, 10)])
    overlap = board.intersection(support)
    assert overlap.area == 0 and isclose(overlap.length, 21)
    assert support.intersection(rail).length > 0
    print("141 sampled poses clear. Contact length per support is 21 mm. No strength claim.")


if __name__ == "__main__":
    check_fit()
