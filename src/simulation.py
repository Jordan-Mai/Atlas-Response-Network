def apply_traffic(graph, multiplier=1.0):
    modified_graph = graph.copy()

    for u, v, key, data in modified_graph.edges(
        keys=True,
        data=True
    ):
        data["travel_time"] *= multiplier

    return modified_graph


def close_road(graph, u, v):
    modified_graph = graph.copy()

    if modified_graph.has_edge(u, v):
        for key in list(modified_graph[u][v].keys()):
            modified_graph.remove_edge(u, v, key)

    return modified_graph


def close_intersection(graph, node):
    modified_graph = graph.copy()

    if modified_graph.has_node(node):
        modified_graph.remove_node(node)

    return modified_graph