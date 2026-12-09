"""Export normalized CTA records as small, inspectable CSV files."""

import csv
from pathlib import Path

from .gtfs_loader import CTA_RAIL_LINE_NAMES, load_connections, load_stations
from .osm_loader import load_osm_attractions


def export_normalized_data(
    raw_data_dir: Path,
    output_dir: Path,
    selected_lines: set[str] = CTA_RAIL_LINE_NAMES,
) -> None:
    """Write normalized CTA station and connection records to ``output_dir``."""
    stations = load_stations(raw_data_dir, selected_lines)
    connections = load_connections(raw_data_dir, selected_lines)
    output_dir.mkdir(parents=True, exist_ok=True)

    station_path = output_dir / "normalized_stations.csv"
    with station_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "station_id",
                "station_name",
                "latitude",
                "longitude",
                "lines",
                "raw_station_name",
            ],
        )
        writer.writeheader()
        for station in sorted(stations.values(), key=lambda item: item.station_id):
            writer.writerow(
                {
                    "station_id": station.station_id,
                    "station_name": station.station_name,
                    "latitude": station.latitude,
                    "longitude": station.longitude,
                    "lines": "/".join(station.lines),
                    "raw_station_name": station.raw_station_name,
                }
            )

    connection_path = output_dir / "normalized_connections.csv"
    with connection_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["from_station_id", "to_station_id", "line"],
        )
        writer.writeheader()
        for connection in sorted(
            connections,
            key=lambda item: (item.from_station_id, item.to_station_id),
        ):
            writer.writerow(
                {
                    "from_station_id": connection.from_station_id,
                    "to_station_id": connection.to_station_id,
                    "line": connection.line,
                }
            )

    attractions = load_osm_attractions(output_dir / "osm_chicago_pois.geojson")
    attraction_path = output_dir / "normalized_attractions.csv"
    with attraction_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "attraction_name",
                "has_name",
                "category",
                "latitude",
                "longitude",
                "source_id",
            ],
        )
        writer.writeheader()
        for attraction in sorted(
            attractions,
            key=lambda item: (item.attraction_name, item.source_id),
        ):
            writer.writerow(
                {
                    "attraction_name": attraction.attraction_name,
                    "has_name": attraction.has_name,
                    "category": attraction.category,
                    "latitude": attraction.latitude,
                    "longitude": attraction.longitude,
                    "source_id": attraction.source_id,
                }
            )


if __name__ == "__main__":
    project_root = Path(__file__).parents[2]
    export_normalized_data(
        project_root / "data" / "google_transit",
        project_root / "data",
    )
    print("Exported normalized station, connection, and attraction CSV files.")

