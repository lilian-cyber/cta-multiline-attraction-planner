from pathlib import Path

from cta_red_line_planner.osm_loader import load_osm_attractions


OSM_PATH = Path(__file__).parents[1] / "data" / "osm_chicago_pois.geojson"


def test_osm_snapshot_keeps_named_and_unnamed_attractions() -> None:
    attractions = load_osm_attractions(OSM_PATH)

    assert attractions
    assert all(attraction.category for attraction in attractions)
    assert all(attraction.source_id for attraction in attractions)
    assert any(attraction.has_name for attraction in attractions)
    assert any(not attraction.has_name for attraction in attractions)
    assert any(
        attraction.attraction_name == "The Art Institute of Chicago"
        for attraction in attractions
    )

