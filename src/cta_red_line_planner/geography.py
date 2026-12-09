"""Geographic calculations used by the attraction planner."""

import math


EARTH_RADIUS_METERS = 6_371_000


def haversine_meters(
    latitude_1: float,
    longitude_1: float,
    latitude_2: float,
    longitude_2: float,
) -> float:
    """Return the straight-line distance between two coordinates in meters."""
    latitude_1_radians = math.radians(latitude_1)
    latitude_2_radians = math.radians(latitude_2)
    latitude_difference = math.radians(latitude_2 - latitude_1)
    longitude_difference = math.radians(longitude_2 - longitude_1)

    a = (
        math.sin(latitude_difference / 2) ** 2
        + math.cos(latitude_1_radians)
        * math.cos(latitude_2_radians)
        * math.sin(longitude_difference / 2) ** 2
    )
    angular_distance = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return EARTH_RADIUS_METERS * angular_distance
