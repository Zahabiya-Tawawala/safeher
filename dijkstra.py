"""Dijkstra's algorithm and Yen's k-shortest-paths, written by hand with heapq."""

import heapq


def dijkstra(graph, start, goal, banned_nodes=(), banned_edges=()):
    """Cheapest path from start to goal as (path, cost); (None, None) if unreachable.

    banned_nodes / banned_edges let Yen's algorithm force a different route.
    """
    if start not in graph or goal not in graph:
        return None, None
    dist = {start: 0.0}
    prev = {}
    visited = set()
    heap = [(0.0, start)]                      # priority queue of (cost, node)
    while heap:
        cost, node = heapq.heappop(heap)
        if node in visited:
            continue
        visited.add(node)
        if node == goal:
            break
        for nxt, w in graph[node].items():     # adjacency list: {node: {neighbour: cost}}
            if nxt in visited or nxt in banned_nodes or (node, nxt) in banned_edges:
                continue
            if cost + w < dist.get(nxt, float("inf")):
                dist[nxt] = cost + w
                prev[nxt] = node
                heapq.heappush(heap, (cost + w, nxt))
    if goal not in dist:
        return None, None
    path = [goal]
    while path[-1] != start:                   # walk the predecessor map backwards
        path.append(prev[path[-1]])
    return path[::-1], dist[goal]


def path_cost(graph, path):
    return sum(graph[a][b] for a, b in zip(path, path[1:]))


def k_shortest_paths(graph, start, goal, k):
    """Yen's algorithm: the k cheapest loop-free paths, as [(cost, path), ...]."""
    first, cost = dijkstra(graph, start, goal)
    if first is None:
        return []
    found = [(cost, first)]
    candidates, seen = [], {tuple(first)}      # min-heap of possible next-best paths
    while len(found) < k:
        last = found[-1][1]
        for i in range(len(last) - 1):
            root = last[:i + 1]                # keep the path up to node i, then detour
            banned_edges = {(p[i], p[i + 1]) for _, p in found
                            if len(p) > i + 1 and p[:i + 1] == root}
            spur, spur_cost = dijkstra(graph, last[i], goal, set(root[:-1]), banned_edges)
            if spur is None:
                continue
            total = root[:-1] + spur
            if tuple(total) not in seen:
                seen.add(tuple(total))
                heapq.heappush(candidates, (path_cost(graph, root) + spur_cost, total))
        if not candidates:
            break
        found.append(heapq.heappop(candidates))
    return found


def distinct_routes(found, k, max_overlap=0.7):
    """Keep paths that share at most 70% of their road segments with a better one."""
    kept = []
    for cost, path in found:
        edges = set(zip(path, path[1:])) | set(zip(path[1:], path))
        if all(len(edges & e) / max(len(path) - 1, 1) <= max_overlap for _, _, e in kept):
            kept.append((cost, path, edges))
        if len(kept) == k:
            break
    return [(c, p) for c, p, _ in kept]
