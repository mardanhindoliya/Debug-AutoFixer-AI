import pickle
from pathlib import Path

import networkx as nx

from agents.coordinator_agent import CoordinatorAgent
from graphs.call_graph import build_call_graph
from graphs.data_flow_graph import extract_data_flow_edges
from graphs.semantic_graph import build_semantic_graph


def main():
    metadata_path = Path("data/function_metadata.pkl")
    if not metadata_path.is_file():
        raise FileNotFoundError(
            "Function metadata is missing. First run: "
            "python scripts/embed_function.py codebase"
        )

    with metadata_path.open("rb") as handle:
        functions = pickle.load(handle)
    if not functions:
        raise ValueError("The function metadata file is empty.")

    print(f"Loaded {len(functions)} functions.")
    call_graph = build_call_graph(functions)
    print(f"Call graph: {call_graph.number_of_nodes()} nodes, "
          f"{call_graph.number_of_edges()} edges")

    data_flow_graph = nx.DiGraph()
    for function in functions:
        graph = extract_data_flow_edges(function["code"], function["name"])
        data_flow_graph.add_nodes_from(graph.nodes(data=True))
        data_flow_graph.add_edges_from(graph.edges(data=True))
    print(f"Data-flow graph: {data_flow_graph.number_of_nodes()} nodes, "
          f"{data_flow_graph.number_of_edges()} edges")

    semantic_graph = build_semantic_graph(functions)
    print(f"Semantic graph: {semantic_graph.number_of_nodes()} nodes, "
          f"{semantic_graph.number_of_edges()} edges")

    issue = input("Describe the bug:\n> ").strip()
    if not issue:
        raise ValueError("Bug description cannot be empty.")

    CoordinatorAgent(
        call_graph, data_flow_graph, semantic_graph, issue, metadata=functions
    ).run()


if __name__ == "__main__":
    main()
