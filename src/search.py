import heapq
import time
from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple
from graph import CityGraph


@dataclass
class SearchResult:
    algorithm: str
    path: List[str]
    distance_km: float
    weighted_cost: float
    nodes_expanded: int
    execution_time_ms: float


def _reconstruct_path(came_from: Dict[str, Optional[str]], current: str) -> List[str]:
    path = []
    while current is not None:
        path.append(current)
        current = came_from[current]
    return path[::-1]


def bfs_search(graph: CityGraph, start: str, goal: str, is_peak: bool = True) -> SearchResult:
    """Busca em Largura (não informada): minimiza número de saltos, ignora pesos."""
    t0 = time.perf_counter()
    queue = deque([start])
    came_from: Dict[str, Optional[str]] = {start: None}
    visited: Set[str] = {start}
    nodes_expanded = 0

    while queue:
        current = queue.popleft()
        nodes_expanded += 1

        if current == goal:
            path = _reconstruct_path(came_from, goal)
            dist, cost = graph.path_metrics(path, is_peak=is_peak)
            elapsed = (time.perf_counter() - t0) * 1000
            return SearchResult("BFS", path, dist, cost, nodes_expanded, elapsed)

        for edge in graph.adjacency[current]:
            if edge.target not in visited:
                visited.add(edge.target)
                came_from[edge.target] = current
                queue.append(edge.target)

    elapsed = (time.perf_counter() - t0) * 1000
    return SearchResult("BFS", [], float("inf"), float("inf"), nodes_expanded, elapsed)


def dfs_search(graph: CityGraph, start: str, goal: str, is_peak: bool = True) -> SearchResult:
    """Busca em Profundidade (não informada): explora ramos até o fim sem garantia de otimalidade."""
    t0 = time.perf_counter()
    stack = [start]
    came_from: Dict[str, Optional[str]] = {start: None}
    visited: Set[str] = set()
    nodes_expanded = 0

    while stack:
        current = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        nodes_expanded += 1

        if current == goal:
            path = _reconstruct_path(came_from, goal)
            dist, cost = graph.path_metrics(path, is_peak=is_peak)
            elapsed = (time.perf_counter() - t0) * 1000
            return SearchResult("DFS", path, dist, cost, nodes_expanded, elapsed)

        for edge in reversed(graph.adjacency[current]):
            if edge.target not in visited:
                if edge.target not in came_from:
                    came_from[edge.target] = current
                stack.append(edge.target)

    elapsed = (time.perf_counter() - t0) * 1000
    return SearchResult("DFS", [], float("inf"), float("inf"), nodes_expanded, elapsed)


def astar_search(graph: CityGraph, start: str, goal: str, is_peak: bool = True) -> SearchResult:
    """Busca A*: f(n) = g(n) + h(n), garantindo menor custo ponderado pelo tráfego."""
    t0 = time.perf_counter()
    open_heap: List[Tuple[float, str]] = [(0.0, start)]
    came_from: Dict[str, Optional[str]] = {start: None}
    g_score: Dict[str, float] = {node_id: float("inf") for node_id in graph.nodes}
    g_score[start] = 0.0
    closed_set: Set[str] = set()
    nodes_expanded = 0

    while open_heap:
        _, current = heapq.heappop(open_heap)
        if current in closed_set:
            continue

        closed_set.add(current)
        nodes_expanded += 1

        if current == goal:
            path = _reconstruct_path(came_from, goal)
            dist, cost = graph.path_metrics(path, is_peak=is_peak)
            elapsed = (time.perf_counter() - t0) * 1000
            return SearchResult("A*", path, dist, cost, nodes_expanded, elapsed)

        for edge in graph.adjacency[current]:
            neighbor = edge.target
            if neighbor in closed_set:
                continue

            tentative_g = g_score[current] + edge.cost(is_peak=is_peak)
            if tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score = tentative_g + graph.euclidean_distance(neighbor, goal)
                heapq.heappush(open_heap, (f_score, neighbor))

    elapsed = (time.perf_counter() - t0) * 1000
    return SearchResult("A*", [], float("inf"), float("inf"), nodes_expanded, elapsed)