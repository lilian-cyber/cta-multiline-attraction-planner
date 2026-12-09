from pathlib import Path

from cta_red_line_planner.gtfs_loader import (
    CTA_RAIL_LINE_NAMES,
    load_connections,
    load_stations,
)


DATA_DIR = Path(__file__).parents[1] / "data" / "google_transit"


def test_real_gtfs_can_select_one_line() -> None:
    stations = load_stations(DATA_DIR, {"Red"})

    assert len(stations) == 33
    assert all(station.lines == ("Red",) for station in stations.values())


def test_real_gtfs_can_load_multiple_rail_lines() -> None:
    stations = load_stations(DATA_DIR, CTA_RAIL_LINE_NAMES)
    connections = load_connections(DATA_DIR, CTA_RAIL_LINE_NAMES)

    assert stations
    assert any("Red" in station.lines and "Brown" in station.lines for station in stations.values())
    assert any(connection.line == "Red" for connection in connections)
    assert any(connection.line == "Brown" for connection in connections)
    assert all(station.latitude and station.longitude for station in stations.values())
    assert stations["41420"].station_name == "Addison"
    assert stations["41420"].raw_station_name == "Addison (Red)"


def test_real_gtfs_produces_bidirectional_connections() -> None:
    stations = load_stations(DATA_DIR, {"Red"})
    connections = load_connections(DATA_DIR, {"Red"})

    assert connections
    assert all(
        connection.from_station_id in stations
        and connection.to_station_id in stations
        for connection in connections
    )
    assert all(
        any(
            reverse.from_station_id == connection.to_station_id
            and reverse.to_station_id == connection.from_station_id
            for reverse in connections
        )
        for connection in connections
    )

