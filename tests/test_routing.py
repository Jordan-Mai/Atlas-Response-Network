import networkx as nx
import pytest

from src.routing import calculate_route


def create_test_graph():
    graph = nx.MultiDiGraph()

    graph.add_edge(
        1, 2,
        length=1000,
        travel_time=60
    )

    graph.add_edge(
        2, 3,
        length=1000,
        travel_time=60
    )

    graph.add_edge(
        1, 3,
        length=3000,
        travel_time=240
    )

    return graph


def test_shortest_path():
    graph = create_test_graph()

    result = calculate_route(graph, 1, 3)

    assert result["path"] == [1, 2, 3]
    assert result["distance"] == pytest.approx(2.0)
    assert result["travel_time"] == pytest.approx(2.0)


def test_road_closure():
    graph = create_test_graph()

    graph.remove_edge(2, 3)

    result = calculate_route(graph, 1, 3)

    assert result["path"] == [1, 3]
    assert result["travel_time"] == pytest.approx(4.0)


def test_disconnected_destination():
    graph = create_test_graph()

    graph.remove_edge(2, 3)
    graph.remove_edge(1, 3)

    result = calculate_route(graph, 1, 3)

    assert result is None