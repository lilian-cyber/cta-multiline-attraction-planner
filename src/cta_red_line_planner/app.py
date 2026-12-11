"""Interactive Streamlit map for the CTA multi-line attraction planner."""

import base64
from pathlib import Path

import pydeck as pdk
import streamlit as st
from pydeck.types import String

from cta_red_line_planner.gtfs_loader import (
    CTA_RAIL_LINE_NAMES,
    load_connections,
    load_stations,
)
from cta_red_line_planner.planner import plan_exploration


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
LINE_COLORS = {
    "Red": [198, 12, 48, 220],
    "Brown": [98, 54, 27, 220],
    "Purple": [82, 35, 152, 220],
    "Yellow": [249, 227, 0, 220],
    "Blue": [0, 161, 222, 220],
    "Pink": [226, 126, 166, 220],
    "Green": [0, 155, 58, 220],
    "Orange": [249, 70, 28, 220],
}
_DIAMOND_SVG = """<svg xmlns='http://www.w3.org/2000/svg' width='64' height='64' viewBox='0 0 64 64'>
<polygon points='32,4 60,32 32,60 4,32' fill='#16A34A' stroke='#0A642D' stroke-width='4'/>
</svg>"""
_PERSON_SVG = """<svg xmlns='http://www.w3.org/2000/svg' width='64' height='64' viewBox='0 0 64 64'>
<circle cx='32' cy='12' r='7' fill='#2563EB'/>
<path d='M32 21 L32 42 M32 27 L20 34 M32 27 L44 34 M32 42 L22 56 M32 42 L42 56' fill='none' stroke='#2563EB' stroke-width='5' stroke-linecap='round'/>
</svg>"""
DIAMOND_ICON_ATLAS = (
    "data:image/svg+xml;base64,"
    + base64.b64encode(_DIAMOND_SVG.encode("utf-8")).decode("ascii")
)
PERSON_ICON_ATLAS = (
    "data:image/svg+xml;base64,"
    + base64.b64encode(_PERSON_SVG.encode("utf-8")).decode("ascii")
)


@st.cache_data
def load_map_data():
    """Load the station and connection records used to draw the base map."""
    transit_dir = DATA_DIR / "google_transit"
    return (
        load_stations(transit_dir, CTA_RAIL_LINE_NAMES),
        load_connections(transit_dir, CTA_RAIL_LINE_NAMES),
    )


def _station_label(station) -> str:
    return f"{station.station_name} ({', '.join(station.lines)})"


def _attractions_for_display(items: list[dict[str, object]], limit: int = 5):
    """Prioritize named attractions, then fill remaining slots with unnamed ones."""
    named = [item for item in items if item["has_name"]]
    unnamed = [item for item in items if not item["has_name"]]
    return (named + unnamed)[:limit]


def build_exploration_frames(
    stations,
    connections,
    result,
    target_station_id=None,
    points_per_edge=8,
):
    """Create visual animation frames across the reachable CTA network."""
    reachable = set(result["reachable_stations"])
    seen_edges = set()
    ordered_edges = []
    if target_station_id:
        path = result["reachable_stations"][target_station_id]["path"]
        ordered_edges = [
            (stations[from_id], stations[to_id])
            for from_id, to_id in zip(path, path[1:])
        ]
    else:
        for connection in connections:
            edge_key = tuple(sorted((connection.from_station_id, connection.to_station_id)))
            if (
                edge_key in seen_edges
                or connection.from_station_id not in reachable
                or connection.to_station_id not in reachable
            ):
                continue
            seen_edges.add(edge_key)
            ordered_edges.append(
                (
                    stations[connection.from_station_id],
                    stations[connection.to_station_id],
                )
            )

    frames = []
    for from_station, to_station in ordered_edges:
        for step in range(points_per_edge):
            ratio = step / points_per_edge
            frames.append(
                [
                    from_station.longitude
                    + (to_station.longitude - from_station.longitude) * ratio,
                    from_station.latitude
                    + (to_station.latitude - from_station.latitude) * ratio,
                ]
            )
    if ordered_edges:
        final_station = ordered_edges[-1][1]
        frames.append([final_station.longitude, final_station.latitude])
    return frames


def build_deck(
    stations,
    connections,
    result=None,
    moving_position=None,
    selected_route_target=None,
):
    """Build native Streamlit/PyDeck layers from the CTA data."""
    center_latitude = sum(station.latitude for station in stations.values()) / len(stations)
    center_longitude = sum(station.longitude for station in stations.values()) / len(stations)
    reachable = set(result["reachable_stations"]) if result else set()
    start_station_id = result.get("start_station_id") if result else None
    selected_path = (
        result["reachable_stations"][selected_route_target]["path"]
        if result and selected_route_target
        else []
    )
    selected_route_edges = []
    for from_id, to_id in zip(selected_path, selected_path[1:]):
        from_station = stations[from_id]
        to_station = stations[to_id]
        selected_route_edges.append(
            {
                "path": [
                    [from_station.longitude, from_station.latitude],
                    [to_station.longitude, to_station.latitude],
                ],
                "color": [37, 99, 235, 255],
                "width": 14,
            }
        )
    edge_rows = []
    for connection in connections:
        from_station = stations[connection.from_station_id]
        to_station = stations[connection.to_station_id]
        is_reachable_edge = (
            connection.from_station_id in reachable
            and connection.to_station_id in reachable
        )
        edge_rows.append(
            {
                "path": [
                    [from_station.longitude, from_station.latitude],
                    [to_station.longitude, to_station.latitude],
                ],
                "line": connection.line,
                "color": LINE_COLORS.get(connection.line, [136, 136, 136, 180]),
                "width": 12 if is_reachable_edge else 8,
                "tooltip": f"{connection.line} Line",
            }
        )

    station_rows = [
        {
            "station_name": station.station_name,
            "lines": ", ".join(station.lines),
            "position": [station.longitude, station.latitude],
            "color": (
                [220, 38, 38, 255]
                if station_id == selected_route_target
                else [124, 58, 237, 255]
                if station_id == start_station_id
                else [37, 99, 235, 255]
                if station_id in selected_path
                else [245, 158, 11, 255]
                if station_id in reachable
                else [80, 80, 80, 220]
            ),
            "radius": (
                160
                if station_id == selected_route_target
                else 140
                if station_id == start_station_id
                else 105
                if station_id in selected_path
                else 90
                if station_id in reachable
                else 45
            ),
            "tooltip": (
                f"Selected destination: {station.station_name} Station"
                if station_id == selected_route_target
                else f"Selected route station: {station.station_name} Station"
                if station_id in selected_path
                else
                f"Starting station: {station.station_name} Station"
                if station_id == start_station_id
                else f"{station.station_name} Station"
            ),
        }
        for station_id, station in stations.items()
    ]

    layers = [
        pdk.Layer(
            "PathLayer",
            data=edge_rows,
            get_path="path",
            get_color="color",
            get_width="width",
            width_min_pixels=3,
            pickable=True,
            id="cta-lines",
        ),
        pdk.Layer(
            "ScatterplotLayer",
            data=station_rows,
            get_position="position",
            get_fill_color="color",
            get_radius="radius",
            radius_min_pixels=3,
            radius_max_pixels=10,
            pickable=True,
            id="cta-stations",
        ),
    ]
    if selected_route_edges:
        layers.append(
            pdk.Layer(
                "PathLayer",
                data=selected_route_edges,
                get_path="path",
                get_color="color",
                get_width="width",
                width_min_pixels=5,
                pickable=False,
                id="selected-route",
            )
        )

    if result:
        attraction_rows = []
        for station_id, items in result["nearby_attractions"].items():
            station = stations[station_id]
            for item in _attractions_for_display(items):
                name = item["attraction_name"] or f"Unnamed {item['category']}"
                attraction_rows.append(
                    {
                        "name": str(name),
                        "category": str(item["category"]),
                        "station": station.station_name,
                        "distance": f"{item['distance_meters']:.0f} meters",
                        "stops": str(item["stops"]),
                        "position": [item["longitude"], item["latitude"]],
                        "icon": "diamond",
                        "tooltip": (
                            f"{name}\n"
                            f"Category: {item['category']}\n"
                            f"Near: {station.station_name}\n"
                            f"Distance: {item['distance_meters']:.0f} meters\n"
                            f"Stops: {item['stops']}"
                        ),
                    }
                )
        layers.append(
            pdk.Layer(
                "IconLayer",
                data=attraction_rows,
                get_position="position",
                get_icon="icon",
                icon_atlas=String(DIAMOND_ICON_ATLAS),
                icon_mapping={
                    "diamond": {
                        "x": 0,
                        "y": 0,
                        "width": 64,
                        "height": 64,
                        "anchorX": 32,
                        "anchorY": 32,
                    }
                },
                get_size=12,
                size_scale=1,
                pickable=True,
                id="nearby-attractions",
            )
        )

    if moving_position:
        layers.append(
            pdk.Layer(
                "IconLayer",
                data=[{"position": moving_position, "icon": "person"}],
                get_position="position",
                get_icon="icon",
                icon_atlas=String(PERSON_ICON_ATLAS),
                icon_mapping={
                    "person": {
                        "x": 0,
                        "y": 0,
                        "width": 64,
                        "height": 64,
                        "anchorX": 32,
                        "anchorY": 32,
                    }
                },
                get_size=24,
                size_scale=1,
                pickable=False,
                id="exploration-marker",
            )
        )

    return pdk.Deck(
        map_style=None,
        initial_view_state=pdk.ViewState(
            latitude=center_latitude,
            longitude=center_longitude,
            zoom=10.8,
        ),
        layers=layers,
        tooltip={"text": "{tooltip}"},
    )


def main() -> None:
    st.set_page_config(
        page_title="Wander Chicago",
        page_icon="🚇",
        layout="wide",
    )
    st.markdown(
        """
        <style>
            .block-container {
                padding-top: 1.25rem;
            }
            .brand-kicker {
                color: #666666;
                font-size: 0.9rem;
                letter-spacing: 0.32rem;
                margin-top: 0.3rem;
                margin-bottom: 0.55rem;
            }
            .brand-title {
                color: #171717;
                font-size: 3.25rem;
                font-style: italic;
                font-weight: 700;
                letter-spacing: -0.08rem;
                line-height: 1.05;
                margin: 0;
            }
            .brand-tagline {
                color: #666666;
                font-size: 1.15rem;
                font-style: italic;
                margin-top: 0.7rem;
                margin-bottom: 0.3rem;
            }
            .legend-panel {
                color: #333333;
                font-size: 0.92rem;
                margin-top: 0.4rem;
                margin-bottom: 0.8rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )
    stations, connections = load_map_data()
    station_options = {
        _station_label(station): station_id
        for station_id, station in sorted(
            stations.items(), key=lambda item: item[1].station_name
        )
    }

    with st.sidebar:
        st.header("Explore")
        selected_label = st.selectbox("Starting station", list(station_options))
        max_stops = st.number_input(
            "Maximum stops",
            min_value=0,
            max_value=10,
            value=2,
            step=1,
        )
        explore, clear = st.columns(2)
        if explore.button("Explore", type="primary", use_container_width=True):
            st.session_state["exploration"] = plan_exploration(
                station_options[selected_label],
                int(max_stops),
                DATA_DIR,
            )
            st.session_state["animation_frame"] = 0
            st.session_state.pop("selected_route_target", None)
            st.session_state["animation_frames"] = build_exploration_frames(
                stations,
                connections,
                st.session_state["exploration"],
            )
        if clear.button("Clear", use_container_width=True):
            st.session_state.pop("exploration", None)
            st.session_state.pop("animation_frame", None)
            st.session_state.pop("animation_frames", None)
            st.session_state.pop("selected_route_target", None)
            st.rerun()

        result = st.session_state.get("exploration")
        if result:
            st.divider()
            st.subheader("Results")
            for station_id, reachability in result["reachable_stations"].items():
                station = stations[station_id]
                attractions = _attractions_for_display(
                    result["nearby_attractions"][station_id]
                )
                is_selected = station_id == st.session_state.get("selected_route_target")
                if st.button(
                    f"{station.station_name} · {reachability['stops']} stops",
                    key=f"result-card-{station_id}",
                    type="secondary",
                    use_container_width=True,
                ):
                    st.session_state["selected_route_target"] = station_id
                    st.session_state["animation_frame"] = 0
                    st.session_state["animation_frames"] = build_exploration_frames(
                        stations,
                        connections,
                        result,
                        target_station_id=station_id,
                    )
                    is_selected = True
                if is_selected:
                    st.caption(" → ".join(stations[item].station_name for item in reachability["path"]))
                    if not attractions:
                        st.info("No mapped attractions found within 1,000 meters.")
                    for attraction in attractions:
                        name = attraction["attraction_name"] or f"Unnamed {attraction['category']}"
                        st.write(
                            f"**{name}** · {attraction['distance_meters']:.0f} m"
                        )

    result = st.session_state.get("exploration")
    st.markdown(
        """
        <div class="brand-kicker">CHICAGO · CTA EXPLORER</div>
        <div class="brand-title">Wander Chicago.</div>
        <div class="brand-tagline">Every stop is a little adventure.</div>
        """,
        unsafe_allow_html=True,
    )
    if result:
        legend = """
        <div class="legend-panel">
            <span style="display:inline-block; width:13px; height:13px; border-radius:50%; background:#7C3AED; margin-right:6px;"></span>
            Starting station
            <span style="display:inline-block; width:13px; height:13px; border-radius:50%; background:#F59E0B; margin:0 6px 0 20px;"></span>
            Reachable station
            <span style="display:inline-block; margin:0 8px 0 20px; color:#16A34A; font-size:1.2rem; line-height:0;">◆</span>
            Nearby attraction
        </div>
        """
    else:
        legend = """
        <div class="legend-panel">
            <span style="display:inline-block; width:13px; height:13px; border-radius:50%; background:#505050; margin-right:6px;"></span>
            CTA station
        </div>
        """
    st.markdown(legend, unsafe_allow_html=True)
    @st.fragment(run_every=0.15)
    def render_map():
        current_result = st.session_state.get("exploration")
        position = None
        if current_result:
            frames = st.session_state.get("animation_frames") or build_exploration_frames(
                stations,
                connections,
                current_result,
                target_station_id=st.session_state.get("selected_route_target"),
            )
            if frames:
                frame_number = st.session_state.get("animation_frame", 0)
                position = frames[frame_number % len(frames)]
                st.session_state["animation_frame"] = (frame_number + 1) % len(frames)
        st.pydeck_chart(
            build_deck(
                stations,
                connections,
                current_result,
                position,
                st.session_state.get("selected_route_target"),
            ),
            height=680,
            width="stretch",
            key="cta-exploration-map",
            alt="Interactive map of CTA stations, rail lines, and nearby attractions",
        )

    render_map()


if __name__ == "__main__":
    main()
