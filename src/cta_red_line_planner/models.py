"""Normalized records used by the CTA attraction planner.

The raw GTFS and OpenStreetMap files have different schemas. These classes
define the smaller, stable schema that the rest of the application will use.
"""

from dataclasses import dataclass


def _validate_coordinates(latitude: float, longitude: float) -> None:
    """Raise ``ValueError`` when coordinates are outside valid Earth ranges."""
    if not -90 <= latitude <= 90:
        raise ValueError("latitude must be between -90 and 90")
    if not -180 <= longitude <= 180:
        raise ValueError("longitude must be between -180 and 180")


@dataclass(frozen=True)
class Station:
    """One physical CTA rail station.

    Invariant: ``station_id`` identifies a parent station, not a directional
    child stop; coordinates are valid latitude/longitude values; and ``lines``
    lists the CTA rail lines serving the physical station.
    """

    station_id: str
    station_name: str
    latitude: float
    longitude: float
    lines: tuple[str, ...]
    raw_station_name: str = ""

    def __post_init__(self) -> None:
        if not self.station_id or not self.station_name:
            raise ValueError("station_id and station_name are required")
        if not self.lines or any(not line for line in self.lines):
            raise ValueError("at least one CTA line is required")
        _validate_coordinates(self.latitude, self.longitude)

@dataclass(frozen=True)
class Connection:
    """A directed connection between two adjacent CTA rail stations.

    Invariant: both station IDs refer to normalized ``Station`` records, the
    endpoints are different, and one connection represents one stop-to-stop
    movement. The reverse direction is represented by a separate record.
    """

    from_station_id: str
    to_station_id: str
    line: str

    def __post_init__(self) -> None:
        if not self.from_station_id or not self.to_station_id:
            raise ValueError("connection endpoints are required")
        if self.from_station_id == self.to_station_id:
            raise ValueError("a connection cannot connect a station to itself")


@dataclass(frozen=True)
class Attraction:
    """A tourism or leisure point of interest from the external data source.

    Invariant: the attraction has a source category and valid
    latitude/longitude coordinates. ``attraction_name`` may be empty because
    OpenStreetMap can contain a valid mapped place without a public name. Its
    nearest reachable station is computed later and is not stored in this raw
    normalized record.
    """

    attraction_name: str
    category: str
    latitude: float
    longitude: float
    source_id: str = ""

    def __post_init__(self) -> None:
        if not self.category:
            raise ValueError("category is required")
        _validate_coordinates(self.latitude, self.longitude)

    @property
    def has_name(self) -> bool:
        """Whether this record has a usable display name."""
        return bool(self.attraction_name.strip())

