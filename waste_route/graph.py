"""Weighted graph representation for city roads and algorithm demos."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple


@dataclass(frozen=True, order=True)
class Edge:
    """A road connecting two collection points."""

    weight: float
    source: str
    destination: str
    directed: bool = False


class WeightedGraph:
    """Adjacency-list graph where vertices are bins and weights are distances."""

    def __init__(self) -> None:
        self._adjacency: Dict[str, Dict[str, float]] = {}

    def add_vertex(self, vertex: str) -> None:
        """Add a collection point if it is not already present."""
        self._adjacency.setdefault(vertex, {})

    def add_edge(
        self, source: str, destination: str, weight: float, bidirectional: bool = True
    ) -> None:
        """Add a road edge.

        Positive roads are normally two-way. Negative demo edges are one-way so
        Bellman-Ford can demonstrate behavior without creating a negative cycle.
        """
        if weight == 0:
            raise ValueError("Road distance must be non-zero.")
        if bidirectional and weight < 0:
            raise ValueError("Negative demo edges must be one-way.")
        if source == destination:
            raise ValueError("A road must connect two different locations.")

        self.add_vertex(source)
        self.add_vertex(destination)
        self._adjacency[source][destination] = weight
        if bidirectional:
            self._adjacency[destination][source] = weight

    @property
    def vertices(self) -> List[str]:
        """Return vertices in insertion order for predictable console output."""
        return list(self._adjacency)

    def neighbors(self, vertex: str) -> Iterable[Tuple[str, float]]:
        """Return all directly connected locations and road distances."""
        return self._adjacency[vertex].items()

    def edges(self) -> List[Edge]:
        """Return display edges, keeping two-way positive roads collapsed."""
        result: List[Edge] = []
        seen = set()
        for source, neighbors in self._adjacency.items():
            for destination, weight in neighbors.items():
                road = frozenset((source, destination))
                reverse_weight = self._adjacency.get(destination, {}).get(source)
                is_two_way = reverse_weight == weight and weight > 0
                if is_two_way:
                    if road in seen:
                        continue
                    result.append(Edge(weight, source, destination, directed=False))
                    seen.add(road)
                else:
                    result.append(Edge(weight, source, destination, directed=True))
        return result

    def arcs(self) -> List[Edge]:
        """Return every directed adjacency entry for algorithm relaxation."""
        return [
            Edge(weight, source, destination, directed=True)
            for source, neighbors in self._adjacency.items()
            for destination, weight in neighbors.items()
        ]

    def __len__(self) -> int:
        return len(self._adjacency)
