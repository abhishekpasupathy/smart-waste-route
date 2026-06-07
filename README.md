# RouteLab Shortest Path Comparison

RouteLab is a local web application for comparing shortest-path algorithms on a
user-entered weighted road network. The application does not preload locations,
roads, or distances.

## Run

```bash
python3 main.py
```

Open `http://127.0.0.1:8000` in a browser.

## Input

Enter:

1. A starting depot.
2. A destination.
3. One two-way road per line in this format:

```text
Place A, Place B, Distance
```

Example input format only:

```text
Depot, Junction, 4
Junction, Destination, 3
Depot, Destination, 10
```

## Algorithms Compared

- Dijkstra: recommended for one shortest-path query on positive weighted roads.
- Bellman-Ford: useful when a graph model permits negative edge weights.
- Floyd-Warshall: useful for repeated shortest-path queries between all pairs.

All algorithms display their path, distance, complexity, and measured runtime.
The recommended algorithm is based on the graph model and query type, not only
on a single runtime measurement.

## Tests

```bash
python3 -m unittest discover -v
```
