import pytest

from cta_red_line_planner.models import Attraction, Connection, Station


def test_normalized_records_store_project_fields() -> None:
    station = Station("40450", "95th/Dan Ryan", 41.7228, -87.6241, ("Red",))
    connection = Connection("40450", "40240", "Red")
    attraction = Attraction("Example Park", "park", 41.72, -87.62)

    assert station.lines == ("Red",)
    assert connection.to_station_id == "40240"
    assert attraction.category == "park"
    assert attraction.has_name


def test_attraction_can_be_unnamed() -> None:
    attraction = Attraction("", "park", 41.72, -87.62)

    assert not attraction.has_name


def test_station_can_serve_multiple_lines() -> None:
    station = Station(
        "x",
        "Example",
        41.0,
        -87.0,
        lines=("Blue", "Orange"),
    )

    assert station.lines == ("Blue", "Orange")

