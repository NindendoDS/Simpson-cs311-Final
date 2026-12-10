# Project 2: USI Pathfinder - pathfinder.py (Parts A & B).

import heapq
from typing import Dict, List, Optional, Set, Tuple

Node = str


def _canonical_pair(a: Node, b: Node) -> Tuple[Node, Node]:
    return (a, b) if a <= b else (b, a)


class Graph:
    def __init__(self, coordinates: Optional[Dict[Node, Tuple[float, float]]] = None):
        self.adjacency: Dict[Node, Dict[Node, float]] = {}
        self.coordinates: Dict[Node, Tuple[float, float]] = dict(coordinates) if coordinates else {}
        self.closed_edges: Set[Tuple[Node, Node]] = set()

    def add_node(self, node: Node, coord: Optional[Tuple[float, float]] = None) -> None:
        """Add a node while preserving any existing edges and neighbors."""
        if node not in self.adjacency:
            self.adjacency[node] = {}
        if coord is not None:
            self.coordinates[node] = coord

    def add_edge(self, a: Node, b: Node, weight: float) -> None:
        """Add a nonnegative undirected edge in both directions."""
        if weight < 0:
            raise ValueError(
                f"Edge weight must be nonnegative, got {weight} for ({a}, {b})."
            )
        self.add_node(a)
        self.add_node(b)
        self.adjacency[a][b] = weight
        self.adjacency[b][a] = weight

    def close_edge(self, a: Node, b: Node) -> None:
        """Mark the undirected edge between a and b as closed."""
        self.closed_edges.add(_canonical_pair(a, b))

    def reopen_edge(self, a: Node, b: Node) -> None:
        """Reopen a previously closed undirected edge."""
        self.closed_edges.discard(_canonical_pair(a, b))

    def is_closed(self, a: Node, b: Node) -> bool:
        """Return True if the undirected edge between a and b is currently closed."""
        return _canonical_pair(a, b) in self.closed_edges

    def neighbors(self, node: Node) -> List[Tuple[Node, float]]:
        """Return (neighbor, weight) pairs for currently open incident edges."""
        if node not in self.adjacency:
            return []
        return [
            (nbr, weight)
            for nbr, weight in self.adjacency[node].items()
            if not self.is_closed(node, nbr)
        ]


def dijkstra(
    graph: Graph,
    start: Node,
    end: Node,
) -> Optional[Tuple[float, List[Node]]]:
    """Shortest path via min-heap Dijkstra over currently open edges.

    Returns (total_travel_time, ordered_path) or None if `end` is unreachable
    from `start`. For a known `start == end`, returns (0, [start]).
    """
    if start not in graph.adjacency or end not in graph.adjacency:
        return None

    if start == end:
        return (0, [start])

    best_dist: Dict[Node, float] = {start: 0}
    parent: Dict[Node, Optional[Node]] = {start: None}
    heap: List[Tuple[float, Node]] = [(0, start)]

    while heap:
        curr_cost, u = heapq.heappop(heap)
        if curr_cost > best_dist.get(u, float("inf")):
            continue

        if u == end:
            path: List[Node] = []
            curr: Optional[Node] = end
            while curr is not None:
                path.append(curr)
                curr = parent[curr]
            path.reverse()
            return (curr_cost, path)

        for v, weight in graph.neighbors(u):
            new_cost = curr_cost + weight
            if new_cost < best_dist.get(v, float("inf")):
                best_dist[v] = new_cost
                parent[v] = u
                heapq.heappush(heap, (new_cost, v))

    return None


def campus_route(
    map_graph: Graph,
    src: Node,
    dest: Node,
) -> Optional[Tuple[float, List[Node]]]:
    """Find the shortest open route from `src` to `dest` using fresh search state."""
    return dijkstra(map_graph, src, dest)