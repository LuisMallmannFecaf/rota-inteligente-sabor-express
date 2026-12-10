from typing import Callable, Dict, List
from graph import CityGraph
from search import SearchResult


def plan_multi_stop_route(
    graph: CityGraph,
    depot: str,
    delivery_nodes: List[str],
    search_fn: Callable[[CityGraph, str, str, bool], SearchResult],
    is_peak: bool = True,
    return_to_depot: bool = True,
) -> Dict:
    """
    Sequencia múltiplas entregas usando heurística do Vizinho Mais Próximo
    combinada com o algoritmo de busca selecionado (A*, BFS ou DFS).
    """
    unvisited = list(dict.fromkeys(delivery_nodes))  # Remove duplicatas preservando ordem
    current = depot
    full_path = [depot]
    total_distance = 0.0
    total_weighted_cost = 0.0
    total_expanded = 0
    total_time_ms = 0.0

    while unvisited:
        # Escolhe o próximo ponto não visitado com menor custo pela função de busca
        best_target = None
        best_result = None

        for candidate in unvisited:
            res = search_fn(graph, current, candidate, is_peak)
            if best_result is None or res.weighted_cost < best_result.weighted_cost:
                best_target = candidate
                best_result = res

        full_path.extend(best_result.path[1:])
        total_distance += best_result.distance_km
        total_weighted_cost += best_result.weighted_cost
        total_expanded += best_result.nodes_expanded
        total_time_ms += best_result.execution_time_ms

        current = best_target
        unvisited.remove(best_target)

    if return_to_depot and current != depot:
        back_res = search_fn(graph, current, depot, is_peak)
        full_path.extend(back_res.path[1:])
        total_distance += back_res.distance_km
        total_weighted_cost += back_res.weighted_cost
        total_expanded += back_res.nodes_expanded
        total_time_ms += back_res.execution_time_ms

    return {
        "full_path": full_path,
        "distance_km": round(total_distance, 2),
        "weighted_cost": round(total_weighted_cost, 2),
        "nodes_expanded": total_expanded,
        "execution_time_ms": round(total_time_ms, 4),
    }