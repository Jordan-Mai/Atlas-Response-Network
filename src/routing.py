import networkx as nx

from src.network import nearest_node


def calculate_route(graph, start, destination):
    try:
        path = nx.dijkstra_path(
            graph,
            start,
            destination,
            weight="travel_time"
        )

        distance = 0
        travel_time = 0

        for u, v in zip(path[:-1], path[1:]):
            edges = graph.get_edge_data(u, v)

            edge = min(
                edges.values(),
                key=lambda e: e["travel_time"]
            )

            distance += edge["length"]
            travel_time += edge["travel_time"]

        return {
            "path": path,
            "distance": distance / 1000,
            "travel_time": travel_time / 60
        }

    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None


def find_best_hospital(graph, start, hospitals):
    best_result = None

    for hospital in hospitals:
        destination = nearest_node(
            graph,
            hospital["latitude"],
            hospital["longitude"]
        )

        route = calculate_route(
            graph,
            start,
            destination
        )

        if route is None:
            continue

        if (
            best_result is None
            or route["travel_time"] < best_result["travel_time"]
        ):
            best_result = {
                **route,
                "hospital": hospital
            }

    return best_result