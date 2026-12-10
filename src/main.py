import os
import matplotlib.pyplot as plt
import pandas as pd
from clustering import cluster_orders_kmeans
from graph import CityGraph
from router import plan_multi_stop_route
from search import astar_search, bfs_search, dfs_search

# Parâmetros operacionais da Sabor Express
DEPOT_NODE = "N0"
NUM_COURIERS = 3
KM_PER_LITER = 35.0       # Consumo médio de moto de entrega
FUEL_PRICE_BRL = 6.10     # Preço médio do combustível (R$/L)
AVG_SPEED_KMH = 30.0      # Velocidade base urbana


def plot_graph_and_clusters(graph: CityGraph, clusters: dict, centroids, output_path: str):
    plt.figure(figsize=(10, 7))
    colors = ["#e63946", "#2a9d8f", "#f4a261", "#457b9d"]

    # Desenha arestas
    for u, edges in graph.adjacency.items():
        for edge in edges:
            v = edge.target
            x_vals = [graph.nodes[u].x, graph.nodes[v].x]
            y_vals = [graph.nodes[u].y, graph.nodes[v].y]
            plt.plot(x_vals, y_vals, color="#cccccc", linestyle="-", linewidth=1.2, zorder=1)
            mid_x, mid_y = (x_vals[0] + x_vals[1]) / 2, (y_vals[0] + y_vals[1]) / 2
            plt.text(mid_x, mid_y, f"{edge.distance_km}km", fontsize=7, color="#666666")

    # Desenha nós comuns
    for nid, node in graph.nodes.items():
        if nid == DEPOT_NODE:
            plt.scatter(node.x, node.y, s=260, c="#1d3557", marker="*", zorder=4, label="Sabor Express (Sede)")
        else:
            plt.scatter(node.x, node.y, s=90, c="#adb5bd", zorder=2)
        plt.text(node.x + 0.12, node.y + 0.12, f"{nid}\n({node.name})", fontsize=8, fontweight="bold")

    # Destaca clusters de entrega
    for cid, node_ids in clusters.items():
        xs = [graph.nodes[n].x for n in node_ids]
        ys = [graph.nodes[n].y for n in node_ids]
        plt.scatter(xs, ys, s=160, c=colors[cid % len(colors)], zorder=3, label=f"Zona {cid + 1} (Entregador {cid + 1})")

    # Centroides K-Means
    plt.scatter(centroids[:, 0], centroids[:, 1], s=180, c="black", marker="X", zorder=5, label="Centroides K-Means")

    plt.title("Sabor Express - Grafo Urbano e Agrupamento de Pedidos (K-Means)", fontsize=12, fontweight="bold")
    plt.xlabel("Coordenada X (km)")
    plt.ylabel("Coordenada Y (km)")
    plt.legend(loc="lower left", fontsize=8)
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def plot_algorithm_comparison(df_comp: pd.DataFrame, output_path: str):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))

    axes[0].bar(df_comp["Algoritmo"], df_comp["Custo Ponderado (Pico)"], color=["#2a9d8f", "#457b9d", "#e76f51"])
    axes[0].set_title("Custo Total da Rota no Horário de Pico")
    axes[0].set_ylabel("Custo Efetivo (km ponderado)")
    axes[0].grid(axis="y", linestyle="--", alpha=0.5)

    axes[1].bar(df_comp["Algoritmo"], df_comp["Nos Expandidos"], color=["#2a9d8f", "#457b9d", "#e76f51"])
    axes[1].set_title("Esforço Computacional (Nós Expandidos)")
    axes[1].set_ylabel("Total de Nós Visitados")
    axes[1].grid(axis="y", linestyle="--", alpha=0.5)

    plt.suptitle("Comparativo de Desempenho: A* vs BFS vs DFS (Todas as Zonas)", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def main():
    os.makedirs("docs", exist_ok=True)

    # 1. Carrega grafo e pedidos
    graph = CityGraph()
    graph.load_from_csv("data/nodes.csv", "data/edges.csv")
    orders_df = pd.read_csv("data/orders.csv")

    print("=" * 70)
    print("ROTA INTELIGENTE - SABOR EXPRESS (OTIMIZAÇÃO DE ENTREGAS COM IA)")
    print("=" * 70)

    # 2. Agrupamento com K-Means
    clusters, centroids, inertia = cluster_orders_kmeans(graph, orders_df, n_couriers=NUM_COURIERS)
    print(f"\n[1] AGRUPAMENTO K-MEANS ({NUM_COURIERS} Entregadores | Inércia: {inertia:.2f}):")
    for cid, nodes in clusters.items():
        print(f"  - Zona {cid + 1} (Entregador {cid + 1}): {nodes}")

    plot_graph_and_clusters(graph, clusters, centroids, "docs/grafo_clusters_kmeans.png")

    # 3. Comparação entre A*, BFS e DFS nas zonas clusterizadas
    algorithms = {
        "A* (Heurístico)": astar_search,
        "BFS (Largura)": bfs_search,
        "DFS (Profundidade)": dfs_search,
    }

    summary_rows = []
    print("\n[2] ROTEAMENTO POR ZONA E COMPARAÇÃO DE ALGORITMOS (HORÁRIO DE PICO):")

    for alg_name, alg_fn in algorithms.items():
        total_dist = 0.0
        total_cost = 0.0
        total_nodes = 0
        total_ms = 0.0

        print(f"\n>>> Algoritmo: {alg_name}")
        for cid, zone_nodes in clusters.items():
            res = plan_multi_stop_route(graph, DEPOT_NODE, zone_nodes, alg_fn, is_peak=True)
            total_dist += res["distance_km"]
            total_cost += res["weighted_cost"]
            total_nodes += res["nodes_expanded"]
            total_ms += res["execution_time_ms"]
            print(
                f"    Zona {cid + 1}: Rota = {' -> '.join(res['full_path'])} | "
                f"Dist = {res['distance_km']} km | Custo Pico = {res['weighted_cost']} | "
                f"Nós = {res['nodes_expanded']}"
            )

        est_time_min = (total_cost / AVG_SPEED_KMH) * 60
        fuel_cost = (total_dist / KM_PER_LITER) * FUEL_PRICE_BRL

        summary_rows.append({
            "Algoritmo": alg_name,
            "Distancia Total (km)": round(total_dist, 2),
            "Custo Ponderado (Pico)": round(total_cost, 2),
            "Tempo Estimado Frota (min)": round(est_time_min, 1),
            "Custo Combustivel (R$)": round(fuel_cost, 2),
            "Nos Expandidos": total_nodes,
            "Tempo Execucao (ms)": round(total_ms, 4),
        })

    # 4. Cenário sem clustering (1 único entregador fazendo tudo em ordem de chegada)
    naive_nodes = orders_df["node_id"].tolist()
    naive_res = plan_multi_stop_route(graph, DEPOT_NODE, naive_nodes, dfs_search, is_peak=True)

    df_summary = pd.DataFrame(summary_rows)
    print("\n[3] TABELA COMPARATIVA FINAL:")
    print(df_summary.to_string(index=False))

    astar_cost = df_summary.loc[0, "Custo Ponderado (Pico)"]
    reduction_pct = ((naive_res["weighted_cost"] - astar_cost) / naive_res["weighted_cost"]) * 100
    print(
        f"\n[4] IMPACTO DE NEGÓCIO: O pipeline (K-Means + A*) reduziu o custo operacional "
        f"de rota em {reduction_pct:.1f}% comparado à operação sem agrupamento e sem heurística."
    )

    plot_algorithm_comparison(df_summary, "docs/comparacao_algoritmos.png")
    print("\nGráficos salvos em: docs/grafo_clusters_kmeans.png e docs/comparacao_algoritmos.png")


if __name__ == "__main__":
    main()