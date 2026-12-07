"""Turns a start and a destination into a ranked list of route options.

No Streamlit code here, so this file can be read (and tested) on its own.
"""

from dijkstra import distinct_routes, k_shortest_paths
from graph import build_graph
from safety_score import SPEED_KMH, route_safety

# A route scoring 78 or more is green, 71 to 78 is yellow, below 71 is red.
GREEN_MIN, YELLOW_MIN = 78, 71
ICONS = {"Safe": "🟢", "Medium": "🟡", "Unsafe": "🔴"}
COLOURS = {"Safe": "#1b9e5a", "Medium": "#f2b705", "Unsafe": "#d62828"}


def rating(score):
    """Safety score (0-100) -> 'Safe', 'Medium' or 'Unsafe'."""
    if score >= GREEN_MIN:
        return "Safe"
    if score >= YELLOW_MIN:
        return "Medium"
    return "Unsafe"


def crime_level(score):
    """Crime-safety score (0-100, low = many crimes) -> a label for the area's crime risk."""
    if score >= 70:
        return "🟢 Low"
    if score >= 45:
        return "🟡 Moderate"
    return "🔴 High"


def find_routes(start, goal, mode, how_many):
    """Return up to `how_many` different routes, safest first.

    Each route is a dict:
        path   - list of place names from start to goal
        km     - total distance          min    - estimated minutes
        safety - overall safety (0-100)  crime  - overall crime-safety (0-100)
        edges  - road details, used later for the segment table
    """
    graph, edges = build_graph(mode)                        # 1. build the graph for Day or Night
    candidates = k_shortest_paths(graph, start, goal, 300)  # 2. Yen's algorithm: 300 cheapest paths
    paths = distinct_routes(candidates, how_many)           # 3. keep only truly different ones

    routes = []
    for _, path in paths:
        km = sum(edges[pair]["distance"] for pair in zip(path, path[1:]))
        routes.append({
            "path": path,
            "km": km,
            "min": km / SPEED_KMH * 60,
            "safety": route_safety(path, edges, mode),
            "crime": route_safety(path, edges, mode, "crime"),
            "edges": edges,
        })

    routes.sort(key=lambda route: route["safety"], reverse=True)   # 4. safest on top
    return routes
