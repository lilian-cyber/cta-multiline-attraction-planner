"""Orchestrate the CTA multi-line exploration pipeline."""

from pathlib import Path
from collections.abc import Iterable

from .gtfs_loader import CTA_RAIL_LINE_NAMES, load_connections, load_stations
from .osm_loader import load_osm_attractions
from .recommendations import find_nearby_attractions
from .routing import find_reachable_stations


def plan_exploration(
    start_station_id: str,
    max_stops: int,
    data_dir: Path,
    max_distance_meters: float = 1_000,
    selected_lines: Iterable[str] = CTA_RAIL_LINE_NAMES,
) -> dict[str, object]:
    """Return reachable stations and nearby attractions from real data files."""
    selected_lines = set(selected_lines)
    station_records = load_stations(data_dir / "google_transit", selected_lines)
    if start_station_id not in station_records:
        raise ValueError(f"unknown CTA station: {start_station_id}")

    connections = load_connections(data_dir / "google_transit", selected_lines)
    attractions = load_osm_attractions(data_dir / "osm_chicago_pois.geojson")
    reachable_stations = find_reachable_stations(
        start_station_id,
        max_stops,
        connections,
    )
    nearby_attractions = find_nearby_attractions(
        reachable_stations,
        station_records,
        attractions,
        max_distance_meters,
    )

    return {
        "start_station_id": start_station_id,
        "max_stops": max_stops,
        "reachable_stations": reachable_stations,
        "nearby_attractions": nearby_attractions,
    }
