import math
from dataclasses import dataclass
from typing import Dict, List, Tuple
import pandas as pd


@dataclass
class Node:
    node_id: str
    name: str
    x: float
    y: float
    node_type: str


@dataclass
class Edge:
    target: str
    distance_km: float
    peak_factor: float

    def cost(self, is_peak: bool = True) -> float:
        """Retorna o custo efetivo (tempo relativo/distância ponderada) da aresta."""
        return self.distance_km * (self.peak_factor if is_peak else 1.0)


class CityGraph:
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.adjacency: Dict[str, List[Edge]] = {}

    def load_from_csv(self, nodes_path: str, edges_path: str) -> None:
        nodes_df = pd.read_csv(nodes_path)
        for _, row in nodes_df.iterrows():
            node = Node(
                node_id=row["node_id"],
                name=row["name"],
                x=float(row["x"]),
                y=float(row["y"]),
                node_type=row["type"],
            )
            self.nodes[node.node_id] = node
            self.adjacency[node.node_id] = []

        edges_df = pd.read_csv(edges_path)
        for _, row in edges_df.iterrows():
            src = row["source"]
            tgt = row["target"]
            dist = float(row["distance_km"])
            peak = float(row["peak_factor"])
            bidirectional = int(row["bidirectional"]) == 1

            self.adjacency[src].append(Edge(target=tgt, distance_km=dist, peak_factor=peak))
            if bidirectional:
                self.adjacency[tgt].append(Edge(target=src, distance_km=dist, peak_factor=peak))

    def euclidean_distance(self, node_a: str, node_b: str) -> float:
        """Heurística admissível h(n): distância em linha reta entre dois nós."""
        a = self.nodes[node_a]
        b = self.nodes[node_b]
        return math.hypot(a.x - b.x, a.y - b.y)

    def path_metrics(self, path: List[str], is_peak: bool = True) -> Tuple[float, float]:
        """Calcula (distância física em km, custo ponderado pelo trânsito) de um caminho."""
        if not path or len(path) < 2:
            return 0.0, 0.0

        total_dist = 0.0
        total_cost = 0.0
        for u, v in zip(path[:-1], path[1:]):
            edge = next((e for e in self.adjacency[u] if e.target == v), None)
            if edge is None:
                raise ValueError(f"Aresta inexistente entre {u} e {v}")
            total_dist += edge.distance_km
            total_cost += edge.cost(is_peak=is_peak)
        return total_dist, total_cost