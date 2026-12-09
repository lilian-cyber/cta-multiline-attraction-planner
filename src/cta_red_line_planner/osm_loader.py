"""Transform the OpenStreetMap GeoJSON snapshot into attraction records."""

import json
from pathlib import Path

from .models import Attraction


def _category(properties: dict[str, object]) -> str | None:
    """Choose the most useful OSM category available on a feature."""
    for key in ("tourism", "leisure", "museum", "zoo", "attraction"):
        value = properties.get(key)
        if value:
            return str(value)
    return None


def load_osm_attractions(geojson_path: Path) -> list[Attraction]:
    """Load valid tourism/leisure point features, including unnamed ones.

    The interface can prioritize records where ``Attraction.has_name`` is
    true, while the normalized dataset keeps all usable source records for
    geographic search.
    """
    with geojson_path.open(encoding="utf-8") as file:
        collection = json.load(file)

    attractions: list[Attraction] = []
    for feature in collection.get("features", []):
        properties = feature.get("properties") or {}
        name = properties.get("name") or properties.get("name:en") or ""
        category = _category(properties)
        geometry = feature.get("geometry") or {}
        coordinates = geometry.get("coordinates")

        if not category:
            continue
        if geometry.get("type") != "Point" or not coordinates:
            continue
        if len(coordinates) < 2:
            continue

        longitude, latitude = coordinates[:2]
        source_id = feature.get("id") or properties.get("@id")
        if source_id is None:
            continue

        attractions.append(
            Attraction(
                attraction_name=str(name).strip(),
                category=category,
                latitude=float(latitude),
                longitude=float(longitude),
                source_id=str(source_id),
            )
        )
    return attractions

