"""Load the CSV data and build the weighted, undirected graph (adjacency list)."""

import pandas as pd

from safety_score import edge_cost


def load_locations():
    """{name: {lat, lon, area, aliases, crimes}} from data/locations.csv."""
    df = pd.read_csv("data/locations.csv").fillna("")
    return {
        r.location_name: {"lat": r.latitude, "lon": r.longitude, "area": r.area,
                          "aliases": [a for a in str(r.aliases).split("|") if a],
                          "crimes": float(r.women_crimes)}
        for r in df.itertuples()
    }


def crime_safety(locations):
    """Turn each place's yearly women-related crime count into a 0-100 score (fewer crimes = higher)."""
    counts = [p["crimes"] for p in locations.values()]
    low, high = min(counts), max(counts)
    return {n: 100 - 85 * (p["crimes"] - low) / (high - low) for n, p in locations.items()}


def build_graph(mode):
    """Return (graph, edges): graph[a][b] = cost, edges[(a, b)] = road attributes."""
    locations = load_locations()
    crime = crime_safety(locations)
    graph, edges = {}, {}
    for r in pd.read_csv("data/roads.csv").to_dict("records"):
        a, b = r["source"], r["destination"]
        r["crime"] = (crime[a] + crime[b]) / 2                      # area crime level of this road
        r["crimes_per_year"] = (locations[a]["crimes"] + locations[b]["crimes"]) / 2
        cost = edge_cost(r, mode)
        graph.setdefault(a, {})[b] = graph.setdefault(b, {})[a] = cost
        edges[(a, b)] = edges[(b, a)] = r
    return graph, edges
