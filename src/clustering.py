from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from graph import CityGraph


def cluster_orders_kmeans(
    graph: CityGraph,
    orders_df: pd.DataFrame,
    n_couriers: int = 3,
    random_state: int = 42,
) -> Tuple[Dict[int, List[str]], np.ndarray, float]:
    """
    Agrupa os pedidos ativos em k zonas de entrega usando K-Means.
    Retorna:
      - dicionário {cluster_id: [lista de node_ids]}
      - coordenadas dos centroides
      - inércia (soma das distâncias quadráticas intra-cluster)
    """
    coords = np.array([[graph.nodes[nid].x, graph.nodes[nid].y] for nid in orders_df["node_id"]])

    k = min(n_couriers, len(orders_df))
    kmeans = KMeans(n_clusters=k, n_init=10, random_state=random_state)
    labels = kmeans.fit_predict(coords)

    orders_df = orders_df.copy()
    orders_df["cluster"] = labels

    clusters: Dict[int, List[str]] = {i: [] for i in range(k)}
    for _, row in orders_df.iterrows():
        clusters[int(row["cluster"])].append(row["node_id"])

    return clusters, kmeans.cluster_centers_, float(kmeans.inertia_)