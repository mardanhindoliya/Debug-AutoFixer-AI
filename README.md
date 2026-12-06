# debug_autofixer-ai

### AI-Powered Automated Bug Detection, Root Cause Analysis & Code Repair

**debug_autofixer-ai** is an AI-assisted debugging and automated code repair system designed to identify potentially faulty functions, analyze code dependencies, and generate focused fixes for Python codebases.

The project combines traditional program analysis techniques with semantic retrieval, graph-based dependency analysis, and Large Language Models (LLMs) to make debugging more structured and context-aware.

Instead of passing an entire codebase to an LLM, the system extracts individual functions using Python AST, converts them into semantic embeddings, and retrieves the most relevant functions based on a developer's bug description.

It then analyzes function relationships through multiple graph representations, identifies relevant dependencies, and uses a coordinated multi-agent workflow to plan and generate potential fixes.

The generated modifications can be validated and reviewed before being applied to the original source code.

> **Project Status:** Work in progress. Core modules for function extraction, semantic retrieval, graph construction, agent-based repair, validation, and patch management are implemented. Further integration testing and evaluation on larger real-world codebases are ongoing.

---

## 1. Key Features

### 1.1 AST-Based Code Understanding

The system uses Python's built-in Abstract Syntax Tree (AST) module to understand the structure of Python source files.

Instead of treating source code as plain text, AST parsing identifies actual programming structures.

**Capabilities:**
- Extracts regular and asynchronous function definitions.
- Retrieves function names, source code, and docstrings.
- Records file paths and function line numbers.
- Supports scanning multiple Python files.
- Skips common environment and cache directories.
- Handles files with syntax or encoding errors by skipping them.

Each extracted function is stored with structured metadata, which is later used for semantic indexing, dependency analysis, and patch generation.

### 1.2 Semantic Code Search Using Embeddings

Traditional keyword-based code search can miss relevant functions when the bug description uses different terminology from the implementation.

To address this, the project uses Sentence Transformers with the `all-MiniLM-L6-v2` model.

The system converts extracted functions into numerical vector representations using:
- Function names
- Function docstrings
- Function source code

These embeddings are normalized and stored in a FAISS vector index.

When a developer reports a bug, the description is converted into an embedding and compared against the indexed functions.

**Technical implementation:**
- Embedding model: `all-MiniLM-L6-v2`
- Vector indexing: FAISS `IndexFlatIP`
- Similarity search: Inner-product search on normalized vectors
- Default retrieval: Top 3 relevant functions

This allows the system to retrieve potentially relevant functions even when the reported issue does not contain the exact function name or keywords.

### 1.3 Multi-Graph Code Relationship Analysis

One of the important components of debug_autofixer-ai is its multi-graph analysis architecture.

A single function may depend on several other functions, variables, and shared operations. Analyzing only the retrieved function may therefore provide incomplete context.

The system constructs three different graph representations.

**A. Call Graph**

Built using NetworkX and AST-based function call detection.

It represents which functions call other functions.

For example:

```text
main()
  |
  v
process_data()
  |
  v
calculate_result()
  |
  v
validate_result()
```

It helps identify:
- Direct function dependencies.
- Functions called by a selected function.
- Functions that call the selected function.
- Potential dependency chains.

**B. Data-Flow Graph**

Uses AST traversal to identify relationships involving:
- Function arguments.
- Assigned variables.
- Function calls.
- Dependencies between variables and functions.

This provides additional structural information about how functions use inputs and operations.

**C. Semantic Graph**

Uses Sentence Transformers and cosine similarity to identify functions with similar contextual meaning.

Functions are connected when their semantic similarity reaches a configurable threshold (default: 0.7).

This helps identify related functions even when they do not directly call one another.

### 1.4 Unified Graph Analysis

The project includes a graph merger designed to combine the three graph representations into a unified relationship model.

It provides additional graph-analysis capabilities:

| Algorithm / Technique | Purpose |
|---|---|
| PageRank | Identify structurally important functions |
| Betweenness Centrality | Identify functions that connect different parts of the graph |
| Strongly Connected Components | Detect circular dependencies |
| Topological Analysis | Help determine dependency-aware fixing order |
| Breadth-First Search | Analyze the impact radius of a function |
| Critical Path Analysis | Explore paths connecting important or potentially risky functions |
| Risk Scoring | Combine structural and other graph-derived signals to prioritize investigation |

The graph merger also calculates importance and risk-related scores using available graph metadata.

These scores are intended to help the planner prioritize functions and understand potential consequences of modifications.

### 1.5 Recursive Dependency Discovery

The project includes recursive function-call discovery.

Starting from a retrieved function, the system can identify its directly called functions and recursively explore further dependencies.

For example:

```text
calculate_total()
       |
       v
calculate_tax()
       |
       v
get_tax_rate()
       |
       v
load_configuration()
```

This helps provide the fixer with relevant helper functions rather than relying only on the initially retrieved function.

The system also includes basic global-variable detection for uppercase identifiers.

### 1.6 Multi-Agent Debugging Architecture

The project uses a modular agent architecture where different agents handle different responsibilities.

**Planner Agent**

The Planner Agent analyzes function relationships and prepares a fixing strategy.

Its responsibilities include:
- Analyzing direct and reverse function dependencies.
- Calculating semantic relevance using bug descriptions and function names.
- Estimating function importance based on dependency information.
- Assigning priorities to candidate functions.
- Selecting a suitable fixing strategy.
- Grouping related functions into execution batches.
- Identifying helper functions that should be included as context.

The planner supports four fixing strategies:

| Strategy | Description |
|---|---|
| Isolated | Fix a function independently |
| Dependent | Include directly related dependencies as context |
| Batch | Consider multiple related functions together |
| Cascading | Consider dependencies across multiple levels |

**Fixer Agent**

The Fixer Agent generates code modifications using a locally running LLM through Ollama.

Its responsibilities include:
- Constructing prompts using the bug description and function context.
- Generating corrected Python functions.
- Extracting code from LLM responses.
- Removing unnecessary Markdown and explanatory text.
- Identifying the target function using AST-based parsing.
- Retrying failed Ollama requests.
- Preserving original function signatures and encouraging minimal changes.

The fixer supports configurable local models through `config.json`.

**Validator Agent**

The Validator Agent checks generated code using multiple validation mechanisms.

Its validation components include:

| Validation | Purpose |
|---|---|
| AST Syntax Check | Detect invalid Python syntax |
| Mypy | Identify static type-checking issues |
| Black | Check Python formatting |
| Pytest | Execute available project tests |
| Structure Validation | Check for empty, unchanged, or incomplete generated code |

The enhanced validation workflow can also provide detailed feedback and optionally format generated code using Black.

**Coordinator Agent**

The Coordinator Agent acts as the central orchestrator.

It connects the graph analysis, planner, fixer, validator, and patch management components.

Its responsibilities include:
- Managing the debugging workflow.
- Merging and analyzing graph representations.
- Retrieving function information.
- Managing function context and dependencies.
- Coordinating fix generation.
- Formatting generated code.
- Collecting validation feedback.
- Retrying unsuccessful fixes.
- Managing patch application.
- Supporting post-reindex validation.

The current coordinator implementation supports a maximum of three fix attempts.

### 1.7 Iterative Self-Correction

Rather than treating the first LLM-generated solution as final, the coordinator includes retry logic.

The process follows this approach:

1. Generate a potential code fix.
2. Format the generated code.
3. Run the available validation checks.
4. Collect errors and validation feedback.
5. Construct an improved prompt using the feedback.
6. Request another fix attempt.
7. Continue until validation succeeds or the retry limit is reached.

This creates a feedback-driven debugging workflow.

For example:

```text
       Bug Description
              |
              v
        Generate Fix
              |
              v
        Validate Code
              |
        +-----+-----+
        |           |
       Pass        Fail
        |           |
        v           v
    Apply Fix   Collect Feedback
                    |
                    v
              Improve Prompt
                    |
                    v
                Retry Fix
                    |
                    v
             Maximum 3 Attempts
```

### 1.8 Safe Code Patching

The project includes a dedicated patch utility for replacing individual functions inside Python files.

It uses AST parsing to identify the target function and validate replacement code before modifying the source file.

**Important capabilities:**
- Supports dry-run patch previews.
- Identifies functions using their names and source line numbers.
- Rejects ambiguous duplicate function names when an exact line number is unavailable.
- Validates replacement syntax.
- Ensures the replacement contains the intended function.
- Preserves the original function type (`def` or `async def`).
- Creates a `.bak` backup before applying changes.
- Generates unified diffs for reviewing modifications.
- Maintains a `fix_log.txt` file containing patch information.

The default patch operation is a dry run, which means modifications are not applied unless explicitly requested.

---

## 2. System Architecture

The project follows a modular debugging pipeline connecting code understanding, semantic retrieval, graph analysis, agent coordination, and code modification.

```text
                 USER BUG REPORT
                       |
                       v
              BUG DESCRIPTION INPUT
                       |
                       v
              AST-BASED EXTRACTION
                       |
                       v
              FUNCTION METADATA
                       |
                       v
              SEMANTIC EMBEDDINGS
                       |
                       v
                  FAISS INDEX
                       |
                       v
              RELEVANT FUNCTIONS
                       |
                       v
             MULTI-GRAPH ANALYSIS
                       |
          +------------+------------+
          |            |            |
          v            v            v
       CALL GRAPH   DATA-FLOW   SEMANTIC
                    GRAPH       GRAPH
          |            |            |
          +------------+------------+
                       |
                       v
                GRAPH ANALYSIS
                       |
                       v
             DEPENDENCY DISCOVERY
                       |
                       v
                PLANNER AGENT
                       |
                       v
                 FIXER AGENT
                       |
                       v
               GENERATED PATCH
                       |
                       v
               VALIDATOR AGENT
                       |
                +------+------+
                |             |
              PASS          FAIL
                |             |
                v             v
           PATCH REVIEW   FEEDBACK LOOP
                |             |
                v             v
           PATCH APPLY    RETRY FIX
                |
                v
          BACKUP AND LOGGING
```

The architecture separates individual responsibilities to make the system easier to maintain, test, and extend.

---

## 3. Complete Debugging Workflow

The system is designed around the following stages.

**Stage 1: Bug Reporting**

The developer enters a natural-language description of the issue.

Example:

```text
The application produces incorrect results
when calculating the final amount.
```

**Stage 2: Function Extraction**

The system scans the target Python codebase and extracts function definitions using AST.

Each function is associated with:
- Function name.
- Source code.
- Docstring.
- File location.
- Starting line number.
- Ending line number.

**Stage 3: Semantic Indexing**

The extracted functions are converted into embeddings and stored in a FAISS index.

The index allows future bug descriptions to be compared against the available functions.

**Stage 4: Relevant Function Retrieval**

The reported issue is converted into an embedding and compared against the stored function vectors.

The system retrieves the most semantically relevant functions.

**Stage 5: Graph Construction**

The retrieved codebase metadata is used to construct call, data-flow, and semantic graphs.

**Stage 6: Dependency and Context Analysis**

The system identifies related functions and analyzes their relationships.

This information helps determine which functions should be considered during the repair process.

**Stage 7: Fix Planning**

The Planner Agent creates a fixing strategy based on:
- Semantic relevance.
- Function dependencies.
- Reverse dependencies.
- Function importance.
- Available helper functions.

**Stage 8: Code Generation**

The Fixer Agent sends the relevant context and instructions to the configured local Ollama model.

The generated output is processed to extract the intended Python function.

**Stage 9: Validation**

The Validator Agent evaluates the generated modification using syntax, type, formatting, structural, and test-based checks.

**Stage 10: Feedback and Retry**

If validation fails, the coordinator collects the available feedback and uses it to improve the next generation attempt.

**Stage 11: Patch Management**

The patch utility prepares the source modification, displays a unified diff, and supports safe application with a backup of the original file.

---

## 4. Technology Stack

| Technology | Role in the Project |
|---|---|
| Python | Core development language |
| Python AST | Source-code parsing and function extraction |
| Sentence Transformers | Semantic embedding generation |
| all-MiniLM-L6-v2 | Embedding model |
| FAISS | Vector indexing and similarity search |
| NumPy | Numerical vector operations |
| Scikit-learn | Vector normalization and cosine similarity |
| NetworkX | Graph construction and analysis |
| Ollama | Local LLM inference |
| Gemma 3 | Default configured local model |
| CodeLlama | Alternative model option |
| DeepSeek Coder | Alternative model option |
| Black | Python formatting and formatting checks |
| Mypy | Static type checking |
| Pytest | Automated testing |

---

## 5. Project Structure

```text
debug_autofixer-ai/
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
├── tests/
│   └── test_patch_function.py
│
├── utils/
│   ├── embedding.py
│   ├── patch_function.py
│   └── reindex.py
│
├── .env.example
├── .gitignore
├── config.json
├── diagram.md
├── generate_fix.py
├── main.py
├── pytest.ini
├── requirements.txt
└── README.md
```

### Important Modules

| Module | Responsibility |
|---|---|
| `main.py` | Loads function metadata, constructs graphs, and starts the debugging workflow |
| `generate_fix.py` | Provides an additional direct LLM-based repair workflow |
| `agents/coordinator_agent.py` | Orchestrates debugging, validation, retries, and patch management |
| `agents/planner_agent.py` | Analyzes dependencies and creates fixing strategies |
| `agents/fixer_agent.py` | Generates and extracts corrected Python code |
| `agents/validator_agent.py` | Performs code validation and collects feedback |
| `graphs/call_graph.py` | Builds function call relationships |
| `graphs/data_flow_graph.py` | Extracts variable and function relationships |
| `graphs/semantic_graph.py` | Connects semantically similar functions |
| `graphs/graph_merger.py` | Combines graphs and performs advanced structural analysis |
| `utils/embedding.py` | Performs semantic retrieval from the stored FAISS index |
| `utils/patch_function.py` | Previews and applies function-level modifications |
| `utils/reindex.py` | Rebuilds the function index after codebase changes |
| `scripts/model_switcher.py` | Provides model selection through configuration |
| `tests/test_patch_function.py` | Tests patch preview, backup creation, duplicate detection, and syntax validation |

---

## 6. Installation and Setup

### Prerequisites

- Python 3.10 or compatible version.
- Git.
- pip.
- Ollama installed locally.
- Internet access for initial model and Python dependency downloads.

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd debug_autofixer-ai
```

### Step 2: Create a Virtual Environment

**Windows**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install and Configure Ollama

Download Ollama:

https://ollama.com/

Download the default configured model:

```bash
ollama pull gemma3
```

The `config.json` file contains the model configuration:

```json
{
  "OLLAMA_MODEL": "gemma3"
}
```

Alternative model choices are provided in:

```bash
python scripts/model_switcher.py
```

The model must be downloaded in Ollama before it can be used.

### Step 5: Index the Target Codebase

Place the Python project you want to analyze inside the `codebase/` directory.

Run:

```bash
python scripts/embed_function.py codebase
```

This generates:

```text
data/
├── function_index.index
└── function_metadata.pkl
```

The FAISS index stores the function embeddings, while the metadata file stores the extracted function information.

### Step 6: Start the Debugging System

```bash
python main.py
```

Describe the bug when prompted.

### Step 7: Search Functions Independently

You can also test semantic retrieval without running the complete workflow:

```bash
python scripts/search_function.py
```

### Step 8: Reindex After Code Changes

```bash
python -c "from utils.reindex import reindex_codebase; print(reindex_codebase('codebase'))"
```

### Step 9: Run Tests

```bash
pytest -v
```

---

## 7. Testing and Validation

The project includes tests for its patch-management functionality.

The current test cases cover:

| Test Case | Expected Behaviour |
|---|---|
| Dry-run patch | Original source remains unchanged |
| Patch application | Updated function is written successfully |
| Backup creation | Original source is saved in a `.bak` file |
| Syntax validation | Invalid replacement code is rejected |
| Duplicate function detection | Ambiguous function definitions are rejected without a line number |

Run the test suite using:

```bash
pytest -v
```

The project also includes validation mechanisms using AST, Mypy, Black, and Pytest.

**Note:** These validation mechanisms do not all provide the same level of assurance. Passing syntax or formatting checks does not prove functional correctness. The currently included automated tests focus on patch management; broader end-to-end testing is still required.

---

## 8. Engineering Decisions

### Why AST Instead of Simple Text Processing?

AST provides structured access to Python functions and source locations. This makes function extraction and patch identification more reliable than basic text matching.

### Why Semantic Search Instead of Keyword Search?

Semantic embeddings allow the system to retrieve potentially relevant functions based on meaning rather than exact word matches.

### Why FAISS?

FAISS provides efficient vector similarity search and supports a simple local indexing workflow without requiring a hosted vector database.

### Why Multiple Graph Representations?

Call relationships alone cannot represent every relationship in a codebase.

Combining call, data-flow, and semantic relationships provides different perspectives for understanding potentially relevant functions.

### Why a Multi-Agent Architecture?

Separating planning, code generation, validation, and coordination makes the system modular and easier to extend.

Each component can be improved independently without redesigning the entire debugging pipeline.

### Why Local LLMs?

Ollama allows the system to run supported language models locally.

This reduces dependence on paid external LLM APIs and gives developers more control over model selection and local inference.

---

## 9. Current Limitations

The project is still under development, and several limitations need to be considered:

- Function-level extraction does not provide complete understanding of every Python construct.
- Dynamic imports, reflection, and complex runtime behavior may not be fully captured.
- Semantic similarity does not necessarily indicate that a function contains a bug.
- Data-flow extraction currently uses AST-based structural relationships rather than complete program-wide data-flow analysis.
- Function-name-based graph nodes may be ambiguous when different files contain functions with identical names.
- Static validation cannot guarantee that a generated fix resolves the original issue.
- Pytest validation depends on the availability and quality of the target project's tests.
- Local LLM output can be incorrect or incomplete.
- Large codebases may require additional indexing and graph-performance optimization.
- A dedicated sandbox for executing untrusted generated code is not currently included.

Generated patches should always be reviewed and tested before being accepted.

---

## 10. Future Development

The following improvements are planned to make the system more reliable and scalable.

**Advanced Program Analysis**
- Improve interprocedural data-flow analysis.
- Introduce class and object relationship tracking.
- Improve handling of imports and cross-file dependencies.
- Add better support for runtime stack traces.

**Intelligent Bug Localization**
- Improve ranking of potentially faulty functions.
- Combine semantic retrieval with graph-derived relevance.
- Evaluate retrieval accuracy using benchmark datasets.

**Advanced Agent Coordination**
- Introduce more sophisticated agent communication.
- Improve iterative reasoning and feedback handling.
- Add better recovery mechanisms for unsuccessful repairs.

**Automated Testing and Evaluation**
- Expand unit and integration testing.
- Measure patch acceptance rates.
- Evaluate test-pass rates before and after modifications.
- Compare different embedding models and local LLMs.

**Secure Execution**
- Introduce isolated code execution.
- Test proposed modifications without affecting the original project.
- Improve protection against unsafe generated code.

---

## 11. Project Vision

debug_autofixer-ai explores the intersection of traditional software engineering, program analysis, information retrieval, graph algorithms, and modern AI-based reasoning.

The central idea is that effective automated debugging requires more than generating code from a natural-language prompt. A system should first understand the codebase, identify potentially relevant components, analyze their dependencies, and construct meaningful context before proposing modifications.

By combining AST-based code extraction, semantic search, multi-graph analysis, dependency-aware planning, and iterative LLM-based repair, this project aims to develop a more structured approach to automated software debugging.

The long-term goal is to build an intelligent debugging assistant capable of understanding complex code relationships, identifying potential root causes, generating focused code repairs, and validating modifications with minimal developer intervention.

---

**Built with Python | AST | FAISS | Sentence Transformers | NetworkX | Ollama | Multi-Agent AI**