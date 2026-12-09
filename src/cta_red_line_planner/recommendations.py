"""Combine reachable stations with nearby attractions."""

from .geography import haversine_meters
from .models import Attraction, Station


def find_nearby_attractions(
    reachable_stations: dict[str, dict[str, object]],
    station_records: dict[str, Station],
    attractions: list[Attraction],
    max_distance_meters: float = 1_000,
) -> dict[str, list[dict[str, object]]]:
    """Group attractions by each reachable station within the distance limit.

    An attraction can appear under more than one station when it is within the
    distance limit of multiple reachable stations. This preserves the user's
    route context instead of forcing an attraction into only one station group.
    """
    if max_distance_meters < 0:
        raise ValueError("max_distance_meters cannot be negative")

    nearby_by_station: dict[str, list[dict[str, object]]] = {}

    for station_id, reachability in reachable_stations.items():
        station = station_records[station_id]
        station_attractions: list[dict[str, object]] = []

        for attraction in attractions:
            distance_meters = haversine_meters(
                station.latitude,
                station.longitude,
                attraction.latitude,
                attraction.longitude,
            )
            if distance_meters > max_distance_meters:
                continue

            station_attractions.append(
                {
                    "attraction_name": attraction.attraction_name,
                    "has_name": attraction.has_name,
                    "category": attraction.category,
                    "latitude": attraction.latitude,
                    "longitude": attraction.longitude,
                    "source_id": attraction.source_id,
                    "distance_meters": distance_meters,
                    "stops": reachability["stops"],
                    "path": reachability["path"],
                }
            )

        nearby_by_station[station_id] = sorted(
            station_attractions,
            key=lambda item: (
                float(item["distance_meters"]),
                str(item["attraction_name"]),
            ),
        )

    return nearby_by_station
