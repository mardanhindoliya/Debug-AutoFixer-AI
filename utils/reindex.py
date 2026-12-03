import os
import time

from scripts.embed_function import extract_functions_from_folder, embed_and_store


def reindex_codebase(folder_path: str, verbose: bool = True):
    start = time.time()
    if verbose:
        print(f"Scanning {folder_path} for Python functions...")

    functions = extract_functions_from_folder(folder_path)
    files_found = {item[2]["file_path"] for item in functions}
    if verbose:
        print(f"Found {len(functions)} functions in {len(files_found)} files.")

    count = embed_and_store(functions)
    duration = time.time() - start
    if verbose:
        print(f"Reindex completed in {duration:.2f}s ({count} functions).")
    return {
        "functions_count": count,
        "files_processed": len(files_found),
        "duration": duration,
    }


def reindex_codebase_silent(folder_path: str):
    return reindex_codebase(folder_path, verbose=False)
