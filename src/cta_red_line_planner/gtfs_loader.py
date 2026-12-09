"""Transform the CTA GTFS files into the project's normalized records."""

import csv
import re
from pathlib import Path
from collections.abc import Iterable

from .models import Connection, Station


CTA_RAIL_LINE_CODES = {
    "Red": "Red",
    "Brown": "Brn",
    "Purple": "P",
    "Yellow": "Y",
    "Blue": "Blue",
    "Pink": "Pink",
    "Green": "G",
    "Orange": "Org",
}
CTA_RAIL_LINE_NAMES = frozenset(CTA_RAIL_LINE_CODES)
_GTFS_CODE_TO_LINE_NAME = {
    code: name for name, code in CTA_RAIL_LINE_CODES.items()
}


def _clean_station_name(raw_name: str) -> str:
    """Remove only parenthetical CTA line labels from a display name."""
    match = re.search(r"\s+\(([^()]*)\)$", raw_name)
    if not match:
        return raw_name
    labels = {label.strip() for label in match.group(1).split("/")}
    if labels and labels.issubset(CTA_RAIL_LINE_NAMES):
        return raw_name[: match.start()]
    return raw_name


def _read_trip_ids(data_dir: Path, selected_lines: set[str]) -> set[str]:
    """Return trip IDs whose routes are in ``selected_lines``."""
    selected_route_ids = {
        CTA_RAIL_LINE_CODES[line_name] for line_name in selected_lines
    }
    with (data_dir / "routes.txt").open(newline="", encoding="utf-8") as file:
        available_route_ids = {
            row["route_id"] for row in csv.DictReader(file)
        }
    selected_route_ids &= available_route_ids

    with (data_dir / "trips.txt").open(newline="", encoding="utf-8") as file:
        return {
            row["trip_id"]
            for row in csv.DictReader(file)
            if row["route_id"] in selected_route_ids
        }


def _read_stops(data_dir: Path) -> dict[str, dict[str, str]]:
    """Read the raw GTFS stop table, indexed by ``stop_id``."""
    with (data_dir / "stops.txt").open(newline="", encoding="utf-8") as file:
        return {row["stop_id"]: row for row in csv.DictReader(file)}


def load_stations(
    data_dir: Path,
    selected_lines: Iterable[str],
) -> dict[str, Station]:
    """Load physical stations serving one or more selected CTA rail lines."""
    selected_lines = set(selected_lines)
    trip_ids = _read_trip_ids(data_dir, selected_lines)
    stops = _read_stops(data_dir)
    parent_lines: dict[str, set[str]] = {}

    with (data_dir / "trips.txt").open(newline="", encoding="utf-8") as file:
        trip_lines = {
            row["trip_id"]: _GTFS_CODE_TO_LINE_NAME[row["route_id"]]
            for row in csv.DictReader(file)
            if row["trip_id"] in trip_ids
        }

    with (data_dir / "stop_times.txt").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row["trip_id"] not in trip_ids:
                continue
            parent_id = stops[row["stop_id"]]["parent_station"]
            if parent_id:
                parent_lines.setdefault(parent_id, set()).add(
                    trip_lines[row["trip_id"]]
                )

    stations: dict[str, Station] = {}
    for parent_id, lines in parent_lines.items():
        row = stops[parent_id]
        stations[parent_id] = Station(
            station_id=parent_id,
            station_name=_clean_station_name(row["stop_name"]),
            latitude=float(row["stop_lat"]),
            longitude=float(row["stop_lon"]),
            lines=tuple(sorted(lines)),
            raw_station_name=row["stop_name"],
        )
    return stations


def load_connections(
    data_dir: Path,
    selected_lines: Iterable[str],
) -> set[Connection]:
    """Load directed connections between adjacent selected-line stations.

    Each GTFS trip supplies an ordered sequence. Consecutive directional stops
    are converted to parent-station IDs, and both directions are retained for
    the MVP graph.
    """
    selected_lines = set(selected_lines)
    trip_ids = _read_trip_ids(data_dir, selected_lines)
    stops = _read_stops(data_dir)
    with (data_dir / "trips.txt").open(newline="", encoding="utf-8") as file:
        trip_lines = {
            row["trip_id"]: _GTFS_CODE_TO_LINE_NAME[row["route_id"]]
            for row in csv.DictReader(file)
            if row["trip_id"] in trip_ids
        }
    trip_sequences: dict[str, list[tuple[int, str]]] = {}

    with (data_dir / "stop_times.txt").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row["trip_id"] not in trip_ids:
                continue
            parent_id = stops[row["stop_id"]]["parent_station"]
            if parent_id:
                trip_sequences.setdefault(row["trip_id"], []).append(
                    (int(row["stop_sequence"]), parent_id)
                )

    connections: set[Connection] = set()
    for trip_id, sequence in trip_sequences.items():
        ordered_parent_ids = [
            parent_id
            for _, parent_id in sorted(sequence)
        ]
        for from_id, to_id in zip(ordered_parent_ids, ordered_parent_ids[1:]):
            if from_id == to_id:
                continue
            line = trip_lines[trip_id]
            connections.add(Connection(from_id, to_id, line=line))
            connections.add(Connection(to_id, from_id, line=line))
    return connections



