# DebugMind AI

### AI-assisted debugging for Python codebases

DebugMind AI combines static code analysis, semantic search, dependency graphs, and LLM-based agents to help locate bugs and propose focused code fixes.

Instead of sending an entire project to an LLM, it extracts Python functions, searches for code related to the reported issue, and uses code relationships to provide additional context.

> **Project status:** Work in progress. The architecture and individual modules are implemented, but the complete workflow still needs broader end-to-end testing.

## Features

- **Function extraction:** Extracts Python functions and source locations using Python AST.
- **Semantic search:** Uses Sentence Transformers and FAISS to find functions relevant to a bug description.
- **Code relationship analysis:** Builds call, data-flow, and semantic graphs with NetworkX.
- **Multi-agent workflow:** Organizes debugging through planner, fixer, validator, and coordinator agents.
- **Patch preview:** Supports reviewing a proposed code change before applying it.

## Workflow

1. Enter a description of the bug.
2. Extract functions from the target Python codebase.
3. Search for relevant functions using semantic similarity.
4. Analyze related functions and dependencies through graphs.
5. Generate a proposed fix using the agent workflow.
6. Validate and review the patch before applying it.

## Tech Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Code analysis | Python AST |
| Embeddings | Sentence Transformers |
| Vector search | FAISS |
| Graph analysis | NetworkX |
| Local LLM | Ollama |
| Testing | Pytest |

## Getting Started

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd DebugMind-AI
```

### 2. Create a virtual environment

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

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up Ollama

Install [Ollama](https://ollama.com/) and download the model configured in `config.json`:

```bash
ollama pull gemma3
```

You can change the `OLLAMA_MODEL` value in `config.json` to use another locally available Ollama model.

### 5. Build the function index

Run this command from the project root:

```bash
python scripts/embed_function.py codebase
```

This creates the local function index and metadata files in the `data/` directory.

### 6. Run DebugMind AI

```bash
python main.py
```

Enter a clear description of the bug when prompted.

## Useful Commands

Search for relevant functions:

```bash
python scripts/search_function.py
```

Rebuild the function index after changing the codebase:

```bash
python -c "from utils.reindex import reindex_codebase; reindex_codebase('codebase')"
```

Run tests:

```bash
pytest -q
```

## Safety and Limitations

- Review every generated patch before applying it.
- The patch utility supports dry-run previews; generated changes should not be treated as automatically correct.
- Static analysis cannot capture every aspect of Python's dynamic behavior.
- Results depend on the bug description, embedding quality, and available project tests.
- A successful syntax check does not guarantee that a bug has been fixed.
- Run generated code in an isolated environment. This project does not currently provide a dedicated sandbox for executing untrusted code.

## Future Improvements

- Evaluate bug-localization accuracy on benchmark datasets.
- Measure patch acceptance and test-pass rates.
- Add isolated execution for generated code.
- Improve analysis of classes, methods, and complex dependencies.
- Expand regression testing for the complete agent workflow.

---

DebugMind AI is an ongoing project exploring how traditional program analysis and LLM-based reasoning can work together to make debugging more structured, explainable, and easier to review.