"""Classical graph algorithms used for waste collection route planning."""

from __future__ import annotations

import heapq
import math
from typing import Dict, List, Optional, Tuple

from .graph import Edge, WeightedGraph


def dijkstra(
    graph: WeightedGraph, source: str
) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
    """Find shortest distances from one source using a min-priority queue."""
    distances = {vertex: math.inf for vertex in graph.vertices}
    previous: Dict[str, Optional[str]] = {vertex: None for vertex in graph.vertices}
    distances[source] = 0.0

    priority_queue: List[Tuple[float, str]] = [(0.0, source)]

    visited: set[str] = set()
    while priority_queue:
        current_distance, current = heapq.heappop(priority_queue)

        if current in visited:
            continue
        visited.add(current)

        if current_distance > distances[current]:
            continue

        for neighbor, road_distance in graph.neighbors(current):
            if neighbor in visited:
                continue
            candidate = current_distance + road_distance
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                previous[neighbor] = current
                heapq.heappush(priority_queue, (candidate, neighbor))

    return distances, previous


def reconstruct_dijkstra_path(
    previous: Dict[str, Optional[str]], source: str, destination: str
) -> List[str]:
    """Reconstruct one shortest path from Dijkstra's predecessor map."""
    path: List[str] = []
    current: Optional[str] = destination

    while current is not None:
        path.append(current)
        if current == source:
            return list(reversed(path))
        current = previous[current]
    return []


def bellman_ford(
    graph: WeightedGraph, source: str
) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
    """Find shortest paths by repeatedly relaxing every road."""
    distances = {vertex: math.inf for vertex in graph.vertices}
    previous: Dict[str, Optional[str]] = {vertex: None for vertex in graph.vertices}
    distances[source] = 0.0

    for _ in range(len(graph) - 1):
        changed = False
        for edge in graph.arcs():
            candidate = distances[edge.source] + edge.weight
            if candidate < distances[edge.destination]:
                distances[edge.destination] = candidate
                previous[edge.destination] = edge.source
                changed = True
        if not changed:
            break

    for edge in graph.arcs():
        if distances[edge.source] + edge.weight < distances[edge.destination]:
            raise ValueError("Negative cycle detected; shortest path is undefined.")

    return distances, previous


def floyd_warshall(
    graph: WeightedGraph,
) -> Tuple[Dict[str, Dict[str, float]], Dict[str, Dict[str, Optional[str]]]]:
    """Compute all-pairs shortest paths with dynamic programming."""
    vertices = graph.vertices
    distances = {
        source: {destination: math.inf for destination in vertices}
        for source in vertices
    }
    next_vertex: Dict[str, Dict[str, Optional[str]]] = {
        source: {destination: None for destination in vertices}
        for source in vertices
    }

    for vertex in vertices:
        distances[vertex][vertex] = 0.0
        next_vertex[vertex][vertex] = vertex

    for edge in graph.arcs():
        distances[edge.source][edge.destination] = edge.weight
        next_vertex[edge.source][edge.destination] = edge.destination

    for intermediate in vertices:
        for source in vertices:
            for destination in vertices:
                through_intermediate = (
                    distances[source][intermediate]
                    + distances[intermediate][destination]
                )
                if through_intermediate < distances[source][destination]:
                    distances[source][destination] = through_intermediate
                    next_vertex[source][destination] = next_vertex[source][intermediate]

    for vertex in vertices:
        if distances[vertex][vertex] < 0:
            raise ValueError("Negative cycle detected; shortest path is undefined.")

    return distances, next_vertex


def reconstruct_floyd_path(
    next_vertex: Dict[str, Dict[str, Optional[str]]], source: str, destination: str
) -> List[str]:
    """Reconstruct a shortest path from Floyd-Warshall's next-hop matrix."""
    if next_vertex[source][destination] is None:
        return []

    path = [source]
    while source != destination:
        next_hop = next_vertex[source][destination]
        if next_hop is None:
            return []
        source = next_hop
        path.append(source)
    return path
