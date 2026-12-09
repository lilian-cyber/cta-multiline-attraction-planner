from cta_red_line_planner.models import Connection
from cta_red_line_planner.routing import (
    build_adjacency,
    find_reachable_stations,
)


def test_build_adjacency() -> None:
    connections = [
        Connection("A", "B", "Test"),
        Connection("B", "A", "Test"),
        Connection("B", "C", "Test"),
        Connection("C", "B", "Test"),
    ]

    graph = build_adjacency(connections)

    assert graph == {
        "A": {"B"},
        "B": {"A", "C"},
        "C": {"B"},
    }


def test_build_adjacency_removes_duplicate_edges() -> None:
    connections = [
        Connection("A", "B", "Test"),
        Connection("A", "B", "Test"),
    ]

    graph = build_adjacency(connections)

    assert graph == {"A": {"B"}}


def test_find_reachable_stations_respects_stop_limit() -> None:
    connections = [
        Connection("A", "B", "Test"),
        Connection("B", "A", "Test"),
        Connection("B", "C", "Test"),
        Connection("C", "B", "Test"),
    ]

    reachable = find_reachable_stations("A", 1, connections)

    assert reachable == {
        "A": {"stops": 0, "path": ["A"]},
        "B": {"stops": 1, "path": ["A", "B"]},
    }


def test_find_reachable_stations_returns_path_with_two_stops() -> None:
    connections = [
        Connection("A", "B", "Test"),
        Connection("B", "A", "Test"),
        Connection("B", "C", "Test"),
        Connection("C", "B", "Test"),
    ]

    reachable = find_reachable_stations("A", 2, connections)

    assert reachable["C"] == {
        "stops": 2,
        "path": ["A", "B", "C"],
    }


def test_bfs_can_cross_a_shared_transfer_station() -> None:
    connections = [
        Connection("Red A", "Shared", "Red"),
        Connection("Shared", "Red A", "Red"),
        Connection("Shared", "Brown B", "Brown"),
        Connection("Brown B", "Shared", "Brown"),
    ]

    reachable = find_reachable_stations("Red A", 2, connections)

    assert reachable["Brown B"] == {
        "stops": 2,
        "path": ["Red A", "Shared", "Brown B"],
    }
