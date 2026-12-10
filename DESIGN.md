# USI Pathfinder - System Design

## 1. Component Overview

```text
CampusMap.py
    provides waypoints and undirected edges
            |
            v
Graph (pathfinder.py)
    stores nodes, adjacency, coordinates, and closed edges
            |
            v
dijkstra(graph, start, end)
    finds the lowest-cost open route
            |
            v
campus_route(graph, src, dest)
    calls dijkstra and exposes the route result
            ^
            |
RunCampus.py
    builds schedules, closes/reopens edges, and verifies results
```

`CampusMap.py` supplies the read-only campus data: 10 waypoints, their optional display coordinates, and 16 undirected travel-time edges. `RunCampus.py` constructs a `Graph`, adds the supplied nodes and edges, and converts each schedule into individual route requests.

The routing implementation in `pathfinder.py` remains separate from the simulator. The graph owns its state, while each routing call creates its own search state. This prevents closures or previous searches from permanently changing the graph or changing a route result that was already returned.

## 2. Graph Structure

The `Graph` class follows an adjacency-list design:

| Member | Type | Purpose |
|---|---|---|
| `adjacency` | `dict[node, dict[node, weight]]` | Stores each node and its immediate neighbors |
| `coordinates` | `dict[node, (x, y)]` | Stores optional map-layout metadata |
| `closed_edges` | `set[(node_a, node_b)]` | Tracks edges that are temporarily unavailable |

Each undirected edge is stored in both directions. For example, adding `("BEC", "SCI", 4)` creates:

```text
BEC -> SCI with weight 4
SCI -> BEC with weight 4
```

Negative weights are rejected when an edge is added. Adding an existing node does not replace or remove its neighbors.

## 3. Edge Closures

Closures use canonical undirected pairs. `_canonical_pair(a, b)` orders the two node names so that closing `"SCI", "UC"` and closing `"UC", "SCI"` refer to the same edge.

- `close_edge(a, b)` adds the canonical pair to `closed_edges`.
- `reopen_edge(a, b)` removes the canonical pair from `closed_edges`.
- `is_closed(a, b)` tests the canonical pair.
- `neighbors(node)` excludes every currently closed incident edge.

Closure state is separate from `adjacency`, so closing or reopening an edge never mutates or removes stored edge weights.

## 4. Shortest-Path Search

`dijkstra(graph, start, end)` is implemented with a heap priority queue.

1. Return `None` if either endpoint is not in the graph.
2. Return `(0, [start])` when `start == end`.
3. Initialize `best_dist` with a distance of zero for the start node.
4. Initialize `parent` so the start node has no predecessor.
5. Insert `(0, start)` into the heap.
6. Pop the lowest-cost `(cost, node)` entry.
7. Skip stale heap entries when `cost` is larger than `best_dist[node]`.
8. Return as soon as the end node is popped.
9. Check only open neighbors returned by `graph.neighbors(node)`.
10. Improve `best_dist[v]` and update `parent[v]` when a cheaper route is found.
11. Push the improved candidate and its node onto the heap.
12. Return `None` if the heap empties before the end is reached.

A route is represented as `(total_travel_time, ordered_path)`. The path is reconstructed by following parent pointers from the destination back to the start, then reversing the node list.

Every call to `dijkstra` initializes fresh `best_dist`, `parent`, and heap values. Re-routing therefore uses the graph's current open-edge state and does not depend on earlier searches.

## 5. Schedule Simulation

`RunCampus.py` performs the following sequence:

1. Build a graph from `WAYPOINTS` and `EDGES`.
2. Route schedules 1-5 before the closure.
3. Close the `"SCI" <-> "UC"` edge.
4. Re-route schedules 1-5 and verify that routes avoid the closed edge.
5. Route schedules 6-10 entirely under the closed-edge state.
6. Reopen `"SCI" <-> "UC"`.
7. Verify that all schedules can still be routed.

Each schedule contains a list of stops. `route_schedule()` splits it into consecutive legs with `zip(schedule, schedule[1:])` and calls `campus_route(graph, src, dest)` for every leg.