"""Tests for the shortest-path comparison dashboard API."""

import unittest

from web_app import build_graph, compare_paths


ROUTE_PAYLOAD = {
    "source": "Depot",
    "destination": "Destination",
    "roads": [
        {"source": "Depot", "destination": "Junction", "distance": 4},
        {"source": "Junction", "destination": "Destination", "distance": 3},
        {"source": "Depot", "destination": "Destination", "distance": 10},
    ],
}

NEGATIVE_EDGE_PAYLOAD = {
    "source": "Depot",
    "destination": "Plant",
    "roads": [
        {"source": "Depot", "destination": "A", "distance": 2},
        {"source": "Depot", "destination": "B", "distance": 5},
        {"source": "B", "destination": "A", "distance": -4},
        {"source": "A", "destination": "Plant", "distance": 2},
        {"source": "B", "destination": "Plant", "distance": 20},
    ],
}


class WebAppTests(unittest.TestCase):
    def test_algorithms_agree_on_shortest_path(self) -> None:
        result = compare_paths(ROUTE_PAYLOAD)

        self.assertEqual(result["summary"]["shortestDistance"], 7.0)
        self.assertEqual(result["summary"]["recommendedAlgorithm"], "Dijkstra")
        self.assertEqual(
            {algorithm["distance"] for algorithm in result["algorithms"]}, {7.0}
        )
        self.assertEqual(
            {tuple(algorithm["path"]) for algorithm in result["algorithms"]},
            {("Depot", "Junction", "Destination")},
        )

    def test_negative_edge_demo_shows_dijkstra_failure(self) -> None:
        result = compare_paths(NEGATIVE_EDGE_PAYLOAD)
        algorithms = {algorithm["id"]: algorithm for algorithm in result["algorithms"]}

        self.assertEqual(result["summary"]["recommendedAlgorithm"], "Bellman-Ford")
        self.assertEqual(algorithms["dijkstra"]["distance"], 4.0)
        self.assertEqual(algorithms["bellman-ford"]["distance"], 3.0)
        self.assertEqual(algorithms["floyd-warshall"]["distance"], 3.0)
        self.assertEqual(algorithms["dijkstra"]["path"], ["Depot", "A", "Plant"])
        self.assertEqual(
            algorithms["bellman-ford"]["path"], ["Depot", "B", "A", "Plant"]
        )

    def test_source_and_destination_must_appear_in_network(self) -> None:
        with self.assertRaisesRegex(ValueError, "Starting depot"):
            build_graph(
                {
                    "source": "Missing",
                    "destination": "Destination",
                    "roads": ROUTE_PAYLOAD["roads"],
                }
            )

    def test_unreachable_destination_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "No path exists"):
            compare_paths(
                {
                    "source": "Depot",
                    "destination": "Destination",
                    "roads": [
                        {"source": "Depot", "destination": "Junction", "distance": 1},
                        {"source": "Destination", "destination": "Other", "distance": 1},
                    ],
                }
            )


if __name__ == "__main__":
    unittest.main()
