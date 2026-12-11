# CTA Multi-Line Attraction Planner

## Project status

The data-processing pipeline and interactive product interface are implemented.
The current version loads all CTA rail lines, builds a shared station graph,
uses BFS to find reachable stations, finds attractions within 1,000 meters
using the Haversine formula, and visualizes the result on an interactive map.

## Goal

Help a traveler explore attractions reachable from a CTA station within a
maximum number of stops and a 1,000-meter straight-line distance rule. The user provides only a starting station and a maximum stop count; the system searches the combined CTA rail network by default.

## Current pipeline

```text
CTA GTFS + OpenStreetMap data
→ normalized station, connection, and attraction records
→ adjacency-list graph
→ BFS reachability search
→ Haversine distance matching
→ attractions grouped by reachable station
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,app]"
```

## Run tests

```bash
PYTHONPATH=src python3 -m pytest -q
```

## Interface

```bash
streamlit run src/cta_red_line_planner/app.py
```

The interface presents a product-style map called **Wander Chicago**. Users
choose a starting station and maximum stop count in the Explore panel. The
initial map shows the CTA lines and stations. After Explore, reachable stations
are highlighted, nearby attractions appear as green diamond markers, and the
results are grouped by station. Clicking a result card highlights its BFS
station path and moves the exploration marker along that selected path.

The UI is decomposed into three layers:

```text
Explore controls
→ Python planning pipeline
→ Map layers and result cards
```

The map separates the starting station, reachable stations, selected route, and
nearby attractions visually so that the user can understand both the result
and the route that produced it.

## Data

The repository expects the CTA GTFS files in `data/google_transit/` and the
OpenStreetMap snapshot below:

```text
data/google_transit/routes.txt
data/google_transit/trips.txt
data/google_transit/stop_times.txt
data/google_transit/stops.txt
data/osm_chicago_pois.geojson
```

The CTA files come from the [CTA GTFS developer resources](https://www.transitchicago.com/developers/gtfs/).
The attraction snapshot was queried from [OpenStreetMap through Overpass Turbo](https://overpass-turbo.eu/).

After downloading and extracting the CTA GTFS archive, place its four files in
`data/google_transit/`. Then regenerate the normalized files with:

```bash
python -m cta_red_line_planner.export_normalized
```

To regenerate normalized CSV files:

```bash
PYTHONPATH=src python3 -m cta_red_line_planner.export_normalized
```

This creates:

```text
data/normalized_stations.csv
data/normalized_connections.csv
data/normalized_attractions.csv
```

