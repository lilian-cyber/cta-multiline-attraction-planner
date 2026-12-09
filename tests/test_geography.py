import pytest

from cta_red_line_planner.geography import haversine_meters


def test_same_coordinate_has_zero_distance() -> None:
    distance = haversine_meters(41.8781, -87.6298, 41.8781, -87.6298)

    assert distance == pytest.approx(0)


def test_distance_is_symmetric() -> None:
    first_to_second = haversine_meters(41.8781, -87.6298, 41.9000, -87.6000)
    second_to_first = haversine_meters(41.9000, -87.6000, 41.8781, -87.6298)

    assert first_to_second == pytest.approx(second_to_first)


def test_one_degree_of_latitude_is_about_111_kilometers() -> None:
    distance = haversine_meters(0, 0, 1, 0)

    assert distance == pytest.approx(111_195, rel=0.01)
