from collections import deque


def build_adjacency(connections):
    """Convert connection records into an adjacency-list graph."""

    adjacency = {}

    for connection in connections:
        from_station = connection.from_station_id
        to_station = connection.to_station_id

        if from_station not in adjacency:
            adjacency[from_station] = set()

        adjacency[from_station].add(to_station)

    return adjacency




def find_reachable_stations(start_station_id, max_stops, connections):
    """Return reachable stations, stop counts, and paths."""

    if max_stops < 0:
        raise ValueError("max_stops cannot be negative")

    adjacency = build_adjacency(connections)
    reachable = {
        start_station_id: {
            "stops": 0,
            "path": [start_station_id],
        }
    }
    queue = deque([(start_station_id, 0, [start_station_id])])

    while queue:
        current_station, current_stops, current_path = queue.popleft()

        if current_stops >= max_stops:
            continue

        for neighbor in sorted(adjacency.get(current_station, set())):
            if neighbor in reachable:
                continue

            next_stops = current_stops + 1
            next_path = current_path + [neighbor]
            reachable[neighbor] = {
                "stops": next_stops,
                "path": next_path,
            }
            queue.append((neighbor, next_stops, next_path))

    return reachable
