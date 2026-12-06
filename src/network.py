from pathlib import Path
import osmnx as ox

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
GRAPH_PATH = DATA_DIR / "road_network.graphml"

CENTER = (33.7850, -118.1800)
RADIUS = 3500


def load_network():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if GRAPH_PATH.exists():
        return ox.load_graphml(GRAPH_PATH)

    graph = ox.graph_from_point(
        CENTER,
        dist=RADIUS,
        network_type="drive",
        simplify=True
    )

    graph = ox.routing.add_edge_speeds(graph)
    graph = ox.routing.add_edge_travel_times(graph)

    ox.save_graphml(graph, GRAPH_PATH)

    return graph


def nearest_node(graph, latitude, longitude):
    return ox.distance.nearest_nodes(
        graph,
        X=longitude,
        Y=latitude
    )


def network_statistics(graph):
    return {
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges()
    }