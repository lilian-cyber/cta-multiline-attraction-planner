from cta_red_line_planner.models import Attraction, Station
from cta_red_line_planner.recommendations import find_nearby_attractions


def test_groups_nearby_attractions_by_reachable_station() -> None:
    stations = {
        "A": Station("A", "Station A", 41.0000, -87.0000, ("Test",)),
        "B": Station("B", "Station B", 41.0100, -87.0000, ("Test",)),
    }
    attractions = [
        Attraction("Nearby Park", "park", 41.0005, -87.0000),
        Attraction("Far Museum", "museum", 42.0000, -87.0000),
    ]
    reachable = {
        "A": {"stops": 0, "path": ["A"]},
        "B": {"stops": 1, "path": ["A", "B"]},
    }

    results = find_nearby_attractions(reachable, stations, attractions)

    assert [item["attraction_name"] for item in results["A"]] == [
        "Nearby Park"
    ]
    assert results["A"][0]["stops"] == 0
    assert results["A"][0]["path"] == ["A"]
    assert results["B"] == []


def test_attraction_can_appear_for_multiple_nearby_stations() -> None:
    stations = {
        "A": Station("A", "Station A", 41.0000, -87.0000, ("Test",)),
        "B": Station("B", "Station B", 41.0050, -87.0000, ("Test",)),
    }
    attractions = [Attraction("Shared Park", "park", 41.0025, -87.0000)]
    reachable = {
        "A": {"stops": 0, "path": ["A"]},
        "B": {"stops": 1, "path": ["A", "B"]},
    }

    results = find_nearby_attractions(reachable, stations, attractions)

    assert len(results["A"]) == 1
    assert len(results["B"]) == 1
