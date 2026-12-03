import networkx as nx
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


def build_semantic_graph(functions: list, threshold: float = 0.7) -> nx.DiGraph:
    """Connect functions whose names, docstrings and code are semantically similar."""
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1.")
    graph = nx.DiGraph()
    if not functions:
        return graph

    descriptions = []
    for item in functions:
        name = item.get("name", "")
        description = item.get("docstring", "")
        code = item.get("code", "")
        graph.add_node(name, type="function", file_path=item.get("file_path", ""))
        descriptions.append(f"{name}\n{description}\n{code}")

    model = SentenceTransformer("all-MiniLM-L6-v2")
    vectors = model.encode(descriptions, convert_to_numpy=True)
    similarities = cosine_similarity(vectors)

    for i in range(len(functions)):
        for j in range(i + 1, len(functions)):
            score = float(similarities[i, j])
            if score >= threshold:
                left = functions[i]["name"]
                right = functions[j]["name"]
                attrs = {
                    "weight": score,
                    "confidence": score,
                    "relationship": "similar",
                    "similarity": score,
                }
                graph.add_edge(left, right, **attrs)
                graph.add_edge(right, left, **attrs)
    return graph
