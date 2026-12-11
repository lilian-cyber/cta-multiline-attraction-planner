# Project Specification

## 1. System purpose

Travelers and local residents sometimes want to explore Chicago spontaneously without choosing a specific destination in advance. Given a CTA starting station and a maximum number of stops, this system helps users
discover reachable stations and nearby attractions that can be visited by
public transportation. It reports the number of stops, the station path, and
attraction information for each reachable area.

## 2. Inputs and outputs

### User inputs

- Starting CTA rail station
- Maximum number of stops

### System outputs

- Reachable CTA station name and identifier
- Number of stops from the starting station
- One valid station path from the starting station
- Nearby attraction name or unnamed-place label, category, coordinates, distance from a reachable station, and the corresponding station

## 3. Data contract

### Station source

- Source/link: [CTA developer resources](https://www.transitchicago.com/developers/gtfs/); the downloaded snapshot is stored under `data/google_transit/`
- Fields used: `station_id`, `station_name`, `latitude`, `longitude`, `lines`, and `raw_station_name`
- Cleaning/transformation: load all CTA rail lines by default, with an internal option to select a subset for testing; merge records with the same physical parent station, remove only parenthetical CTA line labels from the display name, preserve the original name in `raw_station_name`, and retain geographic coordinates
- Assumptions: station coordinates are valid, station identifiers remain consistent within the downloaded data, and a shared physical station is a transfer point without a separately modeled transfer penalty

### Connection source

- Source/link: Derived from ordered CTA rail station data in the CTA GTFS snapshot
- Fields used: `from_station_id`, `to_station_id`, and `line`
- Cleaning/transformation: connect consecutive stations for each loaded CTA rail line in both directions; each edge represents one stop-to-stop movement
- Assumptions: the graph is unweighted and does not model real-time service delays, or transfer penalties

### Attraction source

- Source/link: [OpenStreetMap data queried through Overpass Turbo](https://overpass-turbo.eu/); the downloaded snapshot is `data/osm_chicago_pois.geojson`
- Fields used: `attraction_name`, `has_name`, `category`, `latitude`, `longitude`, and `source_id`
- Cleaning/transformation: keep every point record with a valid category coordinates, and OSM source ID. A missing name does not make the record unusable; retain an empty `attraction_name` and set `has_name` to `false`.The interface should prioritize named records and display unnamed records as, for example, `Unnamed park`. Calculate geographic distance to reachable stations using the Haversine formula.
- Assumptions: latitude and longitude are sufficient for the MVP's straight-line distance rule; the distance is not walking distance

## 4. Data-structure and algorithm decision

- Chosen representation: adjacency-list graph whose nodes are CTA rail stations and whose edges connect consecutive stations
- Chosen algorithm: breadth-first search (BFS) from the user's starting station to find stations within the maximum stop count; calculate attraction distance against reachable stations using the Haversine formula
- Alternative considered: scan a flat ordered list of one rail line's stations and calculate index differences. This could work for a single line, but it would make path reconstruction and future transfer support less natural.
- Why the choice affects correctness or performance: BFS explores stations in increasing number of edges, so the first discovered path to a station is a shortest-stop path in the unweighted MVP graph
- Expected time complexity: BFS is O(V + E), where V is the number of stations and E is the number of adjacent connections. The straightforward attraction check is O(A * R), where A is the number of attractions and R is the number of reachable stations.

## 5. Interface decomposition

The interface separates user intent, computation, and visual feedback:

1. The Explore panel collects only the starting station and maximum stop count.
2. The planning pipeline converts those values into reachable stations, one BFS path per station, and attraction groups.
3. The initial map displays all CTA lines and stations so users can understand the network before searching.
4. After Explore, the map distinguishes the starting station, reachable stations, and nearby attractions with separate marker styles and a legend.
5. Each result card represents one reachable station. Clicking the card selects its stored BFS path, highlights that route on the map, and moves the visual exploration marker along the selected route.


## 6. Falsification line

For a test graph where a station is exactly k adjacent edges from the starting station, the system must include it when the maximum is k and exclude it when the maximum is k - 1. If this fails, the reachability result is incorrect.

## 7. MVP limitations

- The current core pipeline supports selecting one or more CTA rail lines.
- The user does not need to select a line; the default search uses the combined CTA rail graph. Line selection is an internal configuration option.
- Transfers are represented through shared physical station nodes, without modeling transfer time or platform walking.
- The current route result gives a station path but does not yet annotate each transfer with a line-change explanation.
- Attractions are grouped by reachable station; an attraction near multiple stations may appear in more than one station group.
- Nearby means within 1,000 meters in straight-line geographic distance, not actual walking distance.
- The MVP does not model schedules, delays, closures, or real-time service.
- The attraction file is an OSM snapshot and may omit places that are not mapped, categorized, or represented as point features in the downloaded query result.

