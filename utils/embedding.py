import pickle
from pathlib import Path

import faiss
import numpy as np
from sklearn.preprocessing import normalize
from sentence_transformers import SentenceTransformer

INDEX_PATH = Path("data/function_index.index")
METADATA_PATH = Path("data/function_metadata.pkl")
MODEL_NAME = "all-MiniLM-L6-v2"


def search_codebase(query: str, top_k: int = 3):
    """Return the most relevant functions and the complete metadata list."""
    if top_k < 1:
        raise ValueError("top_k must be at least 1.")
    if not INDEX_PATH.is_file() or not METADATA_PATH.is_file():
        raise FileNotFoundError(
            "Function index is missing. Build it first with: "
            "python scripts/embed_function.py codebase"
        )

    index = faiss.read_index(str(INDEX_PATH))
    with METADATA_PATH.open("rb") as handle:
        metadata = pickle.load(handle)
    if index.ntotal == 0 or not metadata:
        return [], metadata

    model = SentenceTransformer(MODEL_NAME)
    vector = model.encode([query], convert_to_numpy=True)
    vector = normalize(np.asarray(vector, dtype="float32"), axis=1)
    scores, indices = index.search(vector, min(top_k, index.ntotal))

    matches = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0 or idx >= len(metadata):
            continue
        item = metadata[idx]
        matches.append({
            **item,
            "score": float(score),
            "file_path": item.get("file_path") or item.get("file"),
        })
    return matches, metadata
