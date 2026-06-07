"""Unit tests for the algorithmic results on the sample city."""

import unittest

from waste_route.algorithms import (
    bellman_ford,
    dijkstra,
    floyd_warshall,
    reconstruct_dijkstra_path,
)
from waste_route.graph import WeightedGraph


DEPOT = "Depot"


def create_test_city() -> WeightedGraph:
    graph = WeightedGraph()
    for source, destination, distance in [
        ("Depot", "A", 2.0),
        ("Depot", "B", 5.0),
        ("A", "B", 1.0),
        ("A", "C", 4.0),
        ("B", "C", 1.0),
        ("B", "D", 5.0),
        ("C", "D", 2.0),
    ]:
        graph.add_edge(source, destination, distance)
    return graph


class AlgorithmTests(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = create_test_city()

    def test_dijkstra_finds_expected_shortest_path(self) -> None:
        distances, previous = dijkstra(self.graph, DEPOT)
        self.assertEqual(distances["D"], 6.0)
        self.assertEqual(
            reconstruct_dijkstra_path(previous, DEPOT, "D"),
            ["Depot", "A", "B", "C", "D"],
        )

    def test_floyd_warshall_matches_dijkstra_from_depot(self) -> None:
        dijkstra_distances, _ = dijkstra(self.graph, DEPOT)
        all_pairs_distances, _ = floyd_warshall(self.graph)
        self.assertEqual(dijkstra_distances, all_pairs_distances[DEPOT])

    def test_bellman_ford_matches_dijkstra_from_depot(self) -> None:
        dijkstra_distances, _ = dijkstra(self.graph, DEPOT)
        bellman_distances, _ = bellman_ford(self.graph, DEPOT)
        self.assertEqual(dijkstra_distances, bellman_distances)


if __name__ == "__main__":
    unittest.main()