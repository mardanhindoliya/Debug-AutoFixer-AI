import ast
import os
import shutil
from difflib import unified_diff
from pathlib import Path


def _function_nodes(tree, name):
    return [
        node for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == name
    ]


def patch_function_in_file(metadata: dict, new_code: str, dry_run: bool = True) -> bool:
    """Preview or apply a replacement for one function.

    Metadata accepts either ``file_path`` or the legacy ``file`` key.
    If duplicate function names exist, ``start_line`` is required to
    identify the intended definition. Changes are syntax-checked and
    backed up before writing.
    """
    file_path = metadata.get("file_path") or metadata.get("file")
    function_name = metadata.get("name")
    if not file_path or not function_name:
        raise ValueError("Metadata must include a file path and function name.")

    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Source file not found: {path}")
    if not new_code or not new_code.strip():
        raise ValueError("Replacement code cannot be empty.")

    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    candidates = _function_nodes(tree, function_name)
    if not candidates:
        raise ValueError(f"Function {function_name!r} was not found in {path}.")

    requested_line = metadata.get("start_line")
    if requested_line is not None:
        candidates = [node for node in candidates if node.lineno == int(requested_line)]
    if len(candidates) != 1:
        raise ValueError(
            f"Found multiple functions named {function_name!r}; provide an exact start_line."
        )

    target = candidates[0]
    replacement_tree = ast.parse(new_code)
    replacement_functions = _function_nodes(replacement_tree, function_name)
    if len(replacement_functions) != 1 or len(replacement_tree.body) != 1:
        raise ValueError("Replacement must contain exactly one top-level target function.")
    replacement_node = replacement_functions[0]
    if type(replacement_node) is not type(target):
        raise ValueError("Replacement must preserve def/async def function type.")

    lines = source.splitlines(keepends=True)
    start = target.lineno - 1
    end = target.end_lineno
    replacement_lines = new_code.strip().splitlines(keepends=True)
    if replacement_lines and not replacement_lines[-1].endswith("\n"):
        replacement_lines[-1] += "\n"

    updated_lines = lines[:start] + replacement_lines + lines[end:]
    updated_source = "".join(updated_lines)
    ast.parse(updated_source)

    diff = unified_diff(
        lines, updated_lines, fromfile=str(path), tofile=f"{path} (updated)",
        lineterm=""
    )
    print("\n".join(diff) or "No changes detected.")

    if dry_run:
        print("Dry run only. Re-run with dry_run=False to apply this patch.")
        return False

    backup_path = Path(str(path) + ".bak")
    shutil.copy2(path, backup_path)
    path.write_text(updated_source, encoding="utf-8")

    log_path = Path("fix_log.txt")
    with log_path.open("a", encoding="utf-8") as log:
        log.write(
            f"\nPatched {path} | function={function_name} | "
            f"issue={metadata.get('issue', 'Not provided')}\n"
        )
    print(f"Patch applied. Backup saved to {backup_path}.")
    return True
