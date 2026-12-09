from pathlib import Path

from cta_red_line_planner.gtfs_loader import CTA_RAIL_LINE_NAMES, load_stations
from cta_red_line_planner.planner import plan_exploration


DATA_DIR = Path(__file__).parents[1] / "data"


def test_plan_exploration_uses_real_data() -> None:
    stations = load_stations(DATA_DIR / "google_transit", CTA_RAIL_LINE_NAMES)
    start_station_id = sorted(stations)[0]

    result = plan_exploration(start_station_id, 1, DATA_DIR)

    assert result["start_station_id"] == start_station_id
    assert result["max_stops"] == 1
    assert set(result["reachable_stations"]) == set(
        result["nearby_attractions"]
    )
    assert start_station_id in result["reachable_stations"]
    assert result["reachable_stations"][start_station_id]["stops"] == 0
