"""Safety score of a road segment and the cost Dijkstra minimises."""

SAFETY_PENALTY = 2.0        # a road with score 0 costs (1 + 2) x its length
SPEED_KMH = 25.0            # average speed for the time estimate

WEIGHTS = {                 # illustrative weights (each set sums to 1); crime is the top priority
    "Day":   {"crime": .35, "activity": .20, "accessibility": .15, "emergency": .15, "incident": .10, "lighting": .05},
    "Night": {"crime": .35, "lighting": .25, "activity": .15, "emergency": .10, "accessibility": .10, "incident": .05},
}


def safety_score(edge, mode):
    """0-100 weighted sum of the segment's attributes (higher = safer)."""
    return sum(w * edge[name] for name, w in WEIGHTS[mode].items())


def edge_cost(edge, mode):
    """distance x (1 + penalty x unsafeness): unsafe roads cost more per km."""
    return edge["distance"] * (1 + SAFETY_PENALTY * (100 - safety_score(edge, mode)) / 100)


def route_safety(route, edges, mode, key=None):
    """Distance-weighted average of a route's segments: overall safety, or one factor via key."""
    pairs = list(zip(route, route[1:]))
    total = sum(edges[p]["distance"] for p in pairs)
    value = (lambda e: safety_score(e, mode)) if key is None else (lambda e: e[key])
    return sum(edges[p]["distance"] * value(edges[p]) for p in pairs) / total
