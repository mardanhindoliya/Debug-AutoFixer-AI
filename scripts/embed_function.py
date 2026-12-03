import ast
import os
import pickle
from pathlib import Path
from typing import Dict, List, Tuple

import faiss
import numpy as np
from sklearn.preprocessing import normalize
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
DEFAULT_INDEX = Path("data/function_index.index")
DEFAULT_METADATA = Path("data/function_metadata.pkl")


def _load_model():
    return SentenceTransformer(MODEL_NAME)


def extract_functions_from_file(file_path: str) -> List[Tuple[str, str, dict]]:
    path = Path(file_path)
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    functions = []
    lines = source.splitlines()

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = node.lineno - 1
            end = node.end_lineno
            code = "\n".join(lines[start:end])
            docstring = ast.get_docstring(node) or ""
            metadata = {
                "name": node.name,
                "code": code,
                "docstring": docstring,
                "file_path": str(path.resolve()),
                "start_line": node.lineno,
                "end_line": end,
            }
            text = f"{node.name}\n{docstring}\n{code}"
            functions.append((node.name, text, metadata))
    return functions


def extract_functions_from_folder(folder_path: str) -> List[Tuple[str, str, dict]]:
    folder = Path(folder_path)
    if not folder.is_dir():
        raise NotADirectoryError(f"Codebase directory not found: {folder}")
    extracted = []
    skip_dirs = {".git", ".venv", "venv", "env", "__pycache__", "autofixer-env"}
    for current, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for filename in sorted(files):
            if filename.endswith(".py"):
                full_path = Path(current) / filename
                try:
                    extracted.extend(extract_functions_from_file(str(full_path)))
                except (OSError, SyntaxError, UnicodeError) as exc:
                    print(f"Skipping {full_path}: {exc}")
    return extracted


def embed_and_store(functions, index_path=DEFAULT_INDEX, metadata_path=DEFAULT_METADATA):
    # Accept the tuple format returned by extract_functions_from_folder.
    records = list(functions)
    if not records:
        raise ValueError("No Python functions were found; index was not created.")

    metadata = [record[2] for record in records]
    texts = [record[1] for record in records]
    model = _load_model()
    vectors = model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
    vectors = normalize(np.asarray(vectors, dtype="float32"), axis=1)

    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    index_path = Path(index_path)
    metadata_path = Path(metadata_path)
    index_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(index_path))
    with metadata_path.open("wb") as handle:
        pickle.dump(metadata, handle)
    print(f"Indexed {len(metadata)} functions.")
    return len(metadata)


def search_functions(query: str, top_k: int = 3):
    from utils.embedding import search_codebase
    matches, _ = search_codebase(query, top_k=top_k)
    for rank, match in enumerate(matches, 1):
        print(
            f"{rank}. {match['name']} "
            f"({match['file_path']}:{match.get('start_line', '?')})"
        )
        print(match["code"])
    return matches


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Build the AutoFixer function index.")
    parser.add_argument("folder", help="Path to the Python codebase to index")
    args = parser.parse_args()
    functions = extract_functions_from_folder(args.folder)
    embed_and_store(functions)
