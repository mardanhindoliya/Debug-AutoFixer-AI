# AutoFixer AI

### An AI-assisted debugging system for Python codebases

I built AutoFixer AI to explore one question: *Can we make debugging a large Python project a little less manual by combining code analysis with an LLM?*

Instead of sending an entire project to an LLM and hoping it finds the bug, the idea is to first understand the codebase, locate the functions that are most likely related to the issue, inspect their dependencies, and then generate and validate a focused fix.

This project is a work in progress. The modules below represent the current architecture; some checks and integrations still need broader end-to-end testing.

---

## What it does

- **Function extraction:** Uses Python's AST to extract functions, their source code, docstrings and line locations.
- **Semantic search:** Creates embeddings with `all-MiniLM-L6-v2` and stores them in a FAISS index.
- **Code relationships:** Builds call, data-flow and semantic graphs to provide more context around a suspicious function.
- **Graph analysis:** Combines graph information to help rank and understand related functions.
- **Multi-agent workflow:** Uses planner, fixer, validator and coordinator agents to organize the debugging process.
- **Validation and patching:** Checks generated code and supports a patch preview before writing changes to the source file.

## How the workflow is connected

```mermaid
flowchart TD
    A[Bug description] --> B[Extract Python functions]
    B --> C[Create semantic embeddings]
    C --> D[Search likely relevant functions]
    D --> E[Build call, data-flow and semantic graphs]
    E --> F[Merge and analyze relationships]
    F --> G[Planner agent]
    G --> H[Fixer agent]
    H --> I[Validator agent]
    I --> J{Validation successful?}
    J -- No --> K[Feedback and retry]
    K --> H
    J -- Yes --> L[Preview patch]
    L --> M[Apply with approval]
```

See [diagram.md](diagram.md) for the more detailed architecture diagram.

## Project structure

The folder layout stays close to the original project so existing modules are easy to find.

```text
AutoFixer-AI/
│
├── agents/
│   ├── coordinator_agent.py
│   ├── fixer_agent.py
│   ├── planner_agent.py
│   └── validator_agent.py
│
├── codebase/
│   └── sample.py
│
├── data/
│   └── .gitkeep
│
├── graphs/
│   ├── call_analysis.py
│   ├── call_graph.py
│   ├── data_flow_graph.py
│   ├── graph_merger.py
│   └── semantic_graph.py
│
├── scripts/
│   ├── embed_function.py
│   ├── model_switcher.py
│   └── search_function.py
│
├── utils/
│   ├── embedding.py
│   ├── patch_function.py
│   └── reindex.py
│
├── tests/
│   └── test_patch_function.py
│
├── config.json
├── .env.example
├── .gitignore
├── diagram.md
├── generate_fix.py
├── main.py
└── requirements.txt
```

## Setup

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd AutoFixer-AI
```

### 2. Create and activate a virtual environment

**Windows**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama

AutoFixer uses a local Ollama model in its fixer workflow. Install Ollama separately, then pull the model configured in `config.json`.

```bash
ollama pull gemma3
```

You can change `OLLAMA_MODEL` in `config.json` to another model available in your Ollama installation.

### 5. Build the function index

Run this from the project root:

```bash
python scripts/embed_function.py codebase
```

This creates:

- `data/function_index.index`
- `data/function_metadata.pkl`

These generated files are intentionally excluded from Git. Build them locally after cloning.

### 6. Run the project

```bash
python main.py
```

Enter a short, specific description of the bug when prompted.

## Useful commands

Search functions by a natural-language issue description:

```bash
python scripts/search_function.py
```

Rebuild the index after changing the target codebase:

```bash
python -c "from utils.reindex import reindex_codebase; reindex_codebase('codebase')"
```

Run the included tests:

```bash
pytest -q
```

## Safety notes

- The patch utility defaults to **dry-run mode**. It shows the proposed diff and does not change the file unless `dry_run=False` is explicitly passed.
- Before an applied patch is written, the updated source is syntax-checked and a `.bak` backup is created.
- The patch utility refuses ambiguous duplicate function names unless the exact `start_line` is supplied.
- Generated code should still be reviewed by a developer. Passing syntax or formatting checks does not prove that a fix is logically correct.
- Run generated code and project tests in an isolated environment. This repository does not yet provide a dedicated sandbox for executing untrusted generated code.

## Current limitations

I want to be clear about what this version does and does not guarantee:

1. Semantic matching depends on the quality of the embedding model and the bug description.
2. Graph edges are static-analysis hints; Python's dynamic behavior can be difficult to infer from AST alone.
3. The current workflow is designed around Python projects.
4. Validation depends on the target repository's installed tools and tests. A clean syntax check is not the same as a verified bug fix.
5. The full multi-agent workflow has not yet been benchmarked on a large, independently labelled bug dataset.

## Tech stack

| Part | Technology |
|---|---|
| Language | Python |
| Static code analysis | AST |
| Semantic embeddings | Sentence Transformers |
| Vector search | FAISS |
| Graph construction and analysis | NetworkX |
| Similarity calculations | scikit-learn |
| Local LLM runtime | Ollama |
| Validation tools | AST, MyPy, Black, Pytest |

## What I want to improve next

- Measure bug-localization accuracy on a repeatable benchmark.
- Track patch acceptance rate and test-pass rate.
- Add isolated execution for generated code.
- Improve handling of classes, methods and duplicate function names throughout the graph pipeline.
- Add regression tests for the complete agent workflow.

## A note

This project is an experiment in combining traditional program analysis with LLM-based reasoning. The goal is not to claim that an LLM can fix every bug automatically. I want the system to give the model better context, make its changes easier to inspect, and reduce the chance of applying an unverified patch.
