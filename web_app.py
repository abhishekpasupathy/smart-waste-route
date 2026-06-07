"""Dependency-free local web app for comparing shortest-path algorithms."""

from __future__ import annotations

import json
import math
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from time import perf_counter
from typing import Any, Callable, Optional

from waste_route.algorithms import (
    bellman_ford,
    dijkstra,
    floyd_warshall,
    reconstruct_dijkstra_path,
    reconstruct_floyd_path,
)
from waste_route.graph import WeightedGraph


HOST = "127.0.0.1"
PORT = 8000
WEB_DIRECTORY = Path(__file__).with_name("web")


def build_graph(payload: dict[str, Any]) -> tuple[WeightedGraph, str, str]:
    """Validate user input and build its road graph."""
    source = str(payload.get("source", "")).strip()
    destination = str(payload.get("destination", "")).strip()
    roads = payload.get("roads")
    if not source:
        raise ValueError("Enter a starting depot.")
    if not destination:
        raise ValueError("Enter a destination.")
    if source == destination:
        raise ValueError("Starting depot and destination must be different.")
    if not isinstance(roads, list) or not roads:
        raise ValueError("Add at least one road.")

    graph = WeightedGraph()
    for index, road in enumerate(roads, start=1):
        if not isinstance(road, dict):
            raise ValueError(f"Road {index} must contain source, destination, and distance.")
        road_source = str(road.get("source", "")).strip()
        road_destination = str(road.get("destination", "")).strip()
        try:
            distance = float(road.get("distance"))
        except (TypeError, ValueError):
            raise ValueError(f"Road {index} has an invalid distance.") from None
        if not road_source or not road_destination:
            raise ValueError(f"Road {index} needs both location names.")
        if not math.isfinite(distance):
            raise ValueError(f"Road {index} distance must be a finite number.")
        graph.add_edge(
            road_source,
            road_destination,
            distance,
            bidirectional=distance > 0,
        )

    for label, location in (("Starting depot", source), ("Destination", destination)):
        if location not in graph.vertices:
            raise ValueError(f'{label} "{location}" does not appear in the road network.')
    return graph, source, destination


def timed(function: Callable[[], Any]) -> tuple[Any, float]:
    """Return a function result and elapsed time in milliseconds."""
    started = perf_counter()
    result = function()
    return result, (perf_counter() - started) * 1000


def path_edges(path: list[str]) -> list[dict[str, str]]:
    """Return consecutive edges for a route path."""
    return [
        {"source": source, "destination": destination}
        for source, destination in zip(path, path[1:])
    ]


def predecessor_edges(previous: dict[str, Optional[str]]) -> list[dict[str, str]]:
    """Return the final predecessor tree produced by a single-source algorithm."""
    return [
        {"source": source, "destination": destination}
        for destination, source in previous.items()
        if source is not None
    ]


def compare_paths(payload: dict[str, Any]) -> dict[str, Any]:
    """Run shortest-path algorithms side by side for one requested route."""
    graph, source, destination = build_graph(payload)

    (dijkstra_result, dijkstra_ms) = timed(lambda: dijkstra(graph, source))
    dijkstra_distances, dijkstra_previous = dijkstra_result

    (bellman_result, bellman_ms) = timed(lambda: bellman_ford(graph, source))
    bellman_distances, bellman_previous = bellman_result

    (floyd_result, floyd_ms) = timed(lambda: floyd_warshall(graph))
    floyd_distances, next_vertex = floyd_result

    if math.isinf(dijkstra_distances[destination]):
        raise ValueError(f'No path exists from "{source}" to "{destination}".')

    has_negative_edges = any(edge.weight < 0 for edge in graph.edges())
    dijkstra_path = reconstruct_dijkstra_path(dijkstra_previous, source, destination)
    bellman_path = reconstruct_dijkstra_path(bellman_previous, source, destination)
    floyd_path = reconstruct_floyd_path(next_vertex, source, destination)
    all_edges = [
        {
            "source": edge.source,
            "destination": edge.destination,
            "directed": edge.directed,
        }
        for edge in graph.edges()
    ]

    algorithms = [
        {
            "id": "dijkstra",
            "name": "Dijkstra",
            "distance": dijkstra_distances[destination],
            "path": dijkstra_path,
            "pathEdges": path_edges(dijkstra_path),
            "workEdges": path_edges(dijkstra_path),
            "graphMode": "Unsafe result" if has_negative_edges else "Final route",
            "timeMs": dijkstra_ms,
            "timeComplexity": "O((V + E) log V)",
            "spaceComplexity": "O(V + E)",
            "bestFor": (
                "Positive weighted roads only"
                if has_negative_edges
                else "One route on positive weighted roads"
            ),
            "recommended": not has_negative_edges,
        },
        {
            "id": "bellman-ford",
            "name": "Bellman-Ford",
            "distance": bellman_distances[destination],
            "path": bellman_path,
            "pathEdges": path_edges(bellman_path),
            "workEdges": predecessor_edges(bellman_previous),
            "graphMode": "Relaxation tree",
            "timeMs": bellman_ms,
            "timeComplexity": "O(VE)",
            "spaceComplexity": "O(V)",
            "bestFor": "Graphs that may contain negative edges",
            "recommended": has_negative_edges,
        },
        {
            "id": "floyd-warshall",
            "name": "Floyd-Warshall",
            "distance": floyd_distances[source][destination],
            "path": floyd_path,
            "pathEdges": path_edges(floyd_path),
            "workEdges": all_edges,
            "graphMode": "All-pairs network",
            "timeMs": floyd_ms,
            "timeComplexity": "O(V³)",
            "spaceComplexity": "O(V²)",
            "bestFor": "Many repeated routes between all locations",
            "recommended": False,
        },
    ]

    shortest_distance = min(item["distance"] for item in algorithms)
    shortest_algorithms = [
        item["name"] for item in algorithms if item["distance"] == shortest_distance
    ]
    roads = [
        {
            "source": edge.source,
            "destination": edge.destination,
            "distance": edge.weight,
            "directed": edge.directed,
        }
        for edge in graph.edges()
    ]
    recommended_algorithm = "Bellman-Ford" if has_negative_edges else "Dijkstra"
    reason = (
        "This graph contains a negative edge, so Dijkstra is shown as the unsafe "
        "demo result. Bellman-Ford is recommended because it correctly handles "
        "negative edges when there is no negative cycle."
        if has_negative_edges
        else (
            "All three algorithms found the same shortest route. Dijkstra is the "
            "most efficient choice for a single query on positive road distances."
        )
    )
    return {
        "source": source,
        "destination": destination,
        "locations": graph.vertices,
        "roads": roads,
        "algorithms": algorithms,
        "summary": {
            "locations": len(graph.vertices),
            "roads": len(roads),
            "shortestDistance": shortest_distance,
            "shortestAlgorithms": shortest_algorithms,
            "recommendedAlgorithm": recommended_algorithm,
            "reason": reason,
        },
    }


class AppHandler(SimpleHTTPRequestHandler):
    """Serve the dashboard and path-comparison API."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(WEB_DIRECTORY), **kwargs)

    def send_json(self, data: Any, status: int = 200) -> None:
        encoded = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_POST(self) -> None:
        if self.path != "/api/compare":
            self.send_json({"error": "Not found."}, 404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("Request body must be a JSON object.")
            self.send_json(compare_paths(payload))
        except (json.JSONDecodeError, ValueError) as error:
            self.send_json({"error": str(error)}, 400)


def main() -> None:
    """Start the local dashboard server."""
    server = ThreadingHTTPServer((HOST, PORT), AppHandler)
    print(f"Path comparison dashboard running at http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
