"""Console formatting helpers kept separate from algorithm implementations."""

from __future__ import annotations

from typing import Dict, List, Optional

from .algorithms import reconstruct_dijkstra_path, reconstruct_floyd_path
from .graph import WeightedGraph


def heading(title: str) -> None:
    print(f"\n{'=' * 78}\n{title}\n{'=' * 78}")


def display_graph(graph: WeightedGraph) -> None:
    heading("CITY GRAPH: ADJACENCY LIST (distances in km)")
    name_width = max(len(vertex) for vertex in graph.vertices)
    for vertex in graph.vertices:
        neighbors = ", ".join(
            f"{neighbor} ({distance:.1f})"
            for neighbor, distance in sorted(graph.neighbors(vertex))
        )
        print(f"{vertex:>{name_width}} -> {neighbors}")


def display_dijkstra(
    distances: Dict[str, float],
    previous: Dict[str, Optional[str]],
    source: str,
) -> None:
    heading(f"DIJKSTRA: SHORTEST PATHS FROM {source}")
    name_width = max(len(vertex) for vertex in distances)
    print(f"{'Destination':<{name_width}} {'Distance':>10}  Path")
    print("-" * 78)
    for destination, distance in distances.items():
        path = reconstruct_dijkstra_path(previous, source, destination)
        print(f"{destination:<{name_width}} {distance:>8.1f} km  {' -> '.join(path)}")


def display_floyd_matrix(
    distances: Dict[str, Dict[str, float]], vertices: List[str]
) -> None:
    heading("FLOYD-WARSHALL: ALL-PAIRS SHORTEST-DISTANCE MATRIX")
    short_names = {
        vertex: "".join(word[0] for word in vertex.split()).upper()[:5]
        for vertex in vertices
    }
    print("      " + " ".join(f"{short_names[v]:>5}" for v in vertices))
    for source in vertices:
        values = " ".join(f"{distances[source][destination]:>5.1f}" for destination in vertices)
        print(f"{short_names[source]:>5} {values}")


def display_mst(edges, total_weight: float) -> None:
    heading("KRUSKAL MST: MINIMUM ROAD COVERAGE")
    for edge in edges:
        print(f"{edge.source:>6} -- {edge.destination:<6} : {edge.weight:.1f} km")
    print(f"\nTotal MST road coverage cost: {total_weight:.1f} km")


def display_tsp_route(
    route: List[str],
    total_distance: float,
    next_vertex: Dict[str, Dict[str, Optional[str]]],
) -> None:
    heading("NEAREST NEIGHBOR TSP: WASTE COLLECTION TOUR")
    print("Collection order:")
    print(" -> ".join(route))

    # Expand each heuristic hop into actual roads for an operational truck route.
    expanded_route: List[str] = []
    for source, destination in zip(route, route[1:]):
        segment = reconstruct_floyd_path(next_vertex, source, destination)
        expanded_route.extend(segment if not expanded_route else segment[1:])

    print("\nActual road route:")
    print(" -> ".join(expanded_route))
    print(f"\nTotal collection tour distance: {total_distance:.1f} km")
