# Supply Chain AI Copilot (Local Edition) Documentation

## 1. Project Identity

**Project name:** Supply Chain AI Copilot (Local Edition)

**Project type:** Fully local AI analytics application

**Primary stack:**

- Python
- Streamlit
- pandas
- Plotly
- Ollama
- `phi3:mini`

**Primary purpose:**

This project allows a user to upload a shipment or order CSV file, ask supply-chain questions in plain English, and receive answers generated from local pandas execution. The model does not directly compute the answer. Instead, it generates Python code that operates on a pandas DataFrame named `df`.

The app is designed to run locally on a laptop, without sending business data to a cloud AI service.

## 2. Executive Summary

The system is a local natural-language analytics assistant for supply-chain data. A user uploads a CSV, asks a question such as "Which warehouse has the highest shipping delay?", and the application:

1. Loads and preprocesses the CSV into a pandas DataFrame.
2. Builds a schema-only prompt using column names, dtypes, and small sample values.
3. Sends that prompt to Ollama using the `phi3:mini` model.
4. Receives Python code from the model.
5. Cleans and validates that code.
6. Executes it in a restricted local environment.
7. Displays the answer and, where possible, a Plotly visualization.

The current version includes several hardening fixes added on **March 10, 2026** to make the app more tolerant of weak local model outputs such as markdown, prose wrappers, `None`, empty output, and trivial responses like `result = df`.

## 3. Current Environment Context

Documented from the current working environment:

- OS: Kali Linux
- Runtime model host: Ollama local server
- Model in use: `phi3:mini`
- App runtime: Streamlit
- Data engine: pandas
- Default execution architecture: LLM generates Python -> AST validation -> safe local execution

Observed operational facts from the repair session:

- Python dependencies installed successfully from `requirements.txt`
- Ollama Python package installed successfully
- Ollama runtime/CLI was initially missing and later installed separately
- `phi3:mini` was successfully pulled locally
- Ollama server was confirmed active on `127.0.0.1:11434`
- Streamlit app launched successfully

## 4. Project Goals

### Functional goals

- Allow non-technical users to ask natural language questions about shipment/order data
- Keep all inference and computation local
- Use pandas for deterministic data analysis
- Show both raw results and charts when useful

### Non-functional goals

- Low setup complexity
- Minimal hardware requirements
- No cloud dependency
- Safer-than-raw-code execution
- Demo-friendly user experience

## 5. System Architecture

### High-level flow

```text
User question
   ->
Streamlit UI
   ->
Prompt assembly from DataFrame schema
   ->
Ollama local inference with phi3:mini
   ->
Python code returned by model
   ->
Code cleaning and extraction
   ->
AST validation and safety checks
   ->
Restricted execution on pandas DataFrame
   ->
Formatted result + optional Plotly chart
```

### Architectural principle

The LLM is not trusted to directly provide the final answer. The LLM is used as a code generator. pandas remains the computation engine.

## 6. Repository Structure

Current project structure:

```text
supply-chain-ai-copilot/
├── app.py
├── data_processor.py
├── local_ai_agent.py
├── visualization.py
├── requirements.txt
├── README.md
├── PROJECT_DOCUMENTATION.md
├── data/
│   └── orders.csv
└── utils/
    ├── __init__.py
    ├── prompt.py
    ├── code_cleaner.py
    └── safe_exec.py
```

## 7. File-by-File Documentation

### [app.py](/home/bharath20/supply-chain-ai-copilot/app.py)

Main Streamlit application entry point.

Responsibilities:

- Sets Streamlit page config
- Manages session state
- Allows CSV upload or uses bundled sample data
- Shows dataset overview in sidebar
- Accepts user questions through chat input
- Calls `LocalSupplyChainAgent`
- Renders results, code, and figures
- Shows a fallback message if model output cannot be executed safely

Important behavior:

- Stores messages in `st.session_state`
- Uses `LocalSupplyChainAgent()` as the main LLM orchestration layer
- If the agent returns fallback output, the UI explicitly tells the user it is showing a fallback dataset summary

### [data_processor.py](/home/bharath20/supply-chain-ai-copilot/data_processor.py)

Dataset ingestion and preprocessing module.

Responsibilities:

- Reads CSV files
- Parses `Order_Date` and `Ship_Date`
- Computes:
  - `Processing_Time`
  - `Shipping_Delay`
- Builds prompt-safe schema metadata
- Produces dataset overview stats for the sidebar

Prompt design choice:

The model is given only metadata and sample values, not the full dataset. This reduces privacy exposure and keeps prompts compact.

### [local_ai_agent.py](/home/bharath20/supply-chain-ai-copilot/local_ai_agent.py)

Core orchestration and safety module.

Responsibilities:

- Connects to Ollama via `ollama.Client`
- Builds the prompt for code generation
- Cleans model output
- Rejects empty, `None`, or trivial full-dataframe responses
- Validates generated Python via AST
- Executes code in a restricted environment
- Falls back to `df.describe(include="all")` if safe execution fails

Important classes and functions:

- `LocalSupplyChainAgent`
- `AgentResponse`
- `execute_pandas_code`
- `validate_generated_code`
- `_call_root_name`
- `_extract_python_code`
- `_is_trivial_dataframe_return`

### [visualization.py](/home/bharath20/supply-chain-ai-copilot/visualization.py)

Rule-based visualization module.

Responsibilities:

- Converts `Series` results into bar charts
- Converts simple `DataFrame` outputs into bar or scatter plots
- Converts numeric scalar outputs into a simple metric bar chart
- Produces short textual summaries of results

Design note:

Visualization does not call the LLM. It is fully deterministic.

### [utils/prompt.py](/home/bharath20/supply-chain-ai-copilot/utils/prompt.py)

Strict system prompt definitions for the model.

Current prompt requirements include:

- Output only valid Python
- No prose
- No markdown
- Always assign to `result`
- Use `df`
- Never return `None`
- Do not return the entire dataframe unless explicitly asked
- Prefer a scalar, Series, or filtered result

This file also includes concrete examples to bias `phi3:mini` toward useful output.

### [utils/code_cleaner.py](/home/bharath20/supply-chain-ai-copilot/utils/code_cleaner.py)

Model output cleanup module.

Responsibilities:

- Strips fenced code blocks such as ```python ... ```
- Returns plain stripped text when no fence is found

This is the first sanitation layer between model output and validation.

### [utils/safe_exec.py](/home/bharath20/supply-chain-ai-copilot/utils/safe_exec.py)

Restricted code execution helper.

Responsibilities:

- Executes code with empty `__builtins__`
- Exposes only:
  - `pd`
  - `df`
- Returns `result` if produced

This file isolates the actual `exec` call from the rest of the application logic.

### [requirements.txt](/home/bharath20/supply-chain-ai-copilot/requirements.txt)

Python dependency manifest.

Key libraries:

- `streamlit`
- `pandas`
- `plotly`
- `ollama`

## 8. Data Model and Expected Columns

The app works best when the dataset includes fields like:

- `Order_ID`
- `Product`
- `Warehouse`
- `Order_Date`
- `Ship_Date`
- `Quantity`
- `Carrier`
- `Destination`
- `Shipping_Cost`

Derived fields added by preprocessing:

- `Processing_Time`
- `Shipping_Delay`

## 9. Execution Pipeline in Detail

### Step 1: Data loading

The app either:

- loads a user-uploaded CSV, or
- loads the default sample file from `data/orders.csv`

### Step 2: Data preprocessing

Dates are parsed. If both `Order_Date` and `Ship_Date` exist:

- `Processing_Time = Ship_Date - Order_Date`
- `Shipping_Delay = Processing_Time`

### Step 3: Prompt construction

The app builds a prompt from:

- strict system instructions
- the DataFrame name `df`
- schema prompt containing columns, dtypes, and sample values
- the user’s natural-language question

### Step 4: Local model generation

Ollama runs `phi3:mini` and returns text intended to be Python.

### Step 5: Code cleaning

The response is sanitized to remove markdown fences and recover Python from wrapped output.

### Step 6: Pre-execution checks

The system rejects:

- empty output
- literal `None`
- trivial whole-dataframe answers such as `result = df`

### Step 7: AST validation

The code is parsed with Python AST and inspected for:

- forbidden patterns like `import`, `exec`, `eval`, `open`, `os.`, `sys.`, `subprocess`
- unsupported node types
- unsupported callable roots
- missing assignment to `result`

### Step 8: Safe execution

The code is executed with a restricted globals dictionary exposing only:

- `pd`
- `df`

### Step 9: Fallback

If execution fails after code generation, the system returns:

`df.describe(include="all")`

This prevents the app from failing completely during demos.

### Step 10: Rendering

The result is:

- shown as a scalar, Series, or table
- optionally charted with Plotly
- shown alongside the generated pandas code

## 10. Root Cause of the Main Failure

### Original observed failure

The app produced errors such as:

- `Blocked generated code: Generated code is not valid Python.`
- `Blocked generated code: Unsupported callable root: None`

### Why it happened

The underlying issue was malformed or weak model output, not a Streamlit or Ollama infrastructure failure.

`phi3:mini` is a small local model. Small local models often produce:

- explanatory text
- markdown code fences
- empty output
- `None`
- over-broad answers like `result = df`

The original validator expected executable Python immediately. When the model returned output that was syntactically wrapped, trivial, or structurally unusual, validation failed.

The `Unsupported callable root: None` error specifically came from the validator trying to infer the root object of a function call in AST. For some nested call shapes or malformed outputs, the inferred root resolved to `None`, causing the code to be blocked even when the user-facing problem appeared to be "the model replied".

### What the failure was not

It was not:

- a Streamlit UI bug
- an Ollama service failure
- a CSV loading bug

It was a model-output robustness problem in the LLM -> Python -> validator chain.

## 11. Timeline and Storyline

This timeline is reconstructed from the current codebase and the repair session on **March 10, 2026**. There is no git history available in this folder, so this should be treated as an engineering reconstruction rather than a commit-by-commit audit.

### Phase 1: Base project creation

The project was originally structured around a local-first architecture:

- Streamlit for UI
- pandas for computation
- Plotly for charts
- Ollama for local inference
- `phi3:mini` as the default LLM

The original README indicates the intended workflow:

1. install dependencies
2. pull `phi3:mini`
3. run Streamlit

### Phase 2: Environment bring-up

During environment setup:

- Python packages from `requirements.txt` installed successfully
- The Python `ollama` package installed successfully
- The Ollama CLI/runtime was initially missing
- Ollama runtime was then installed
- `phi3:mini` was pulled successfully
- Streamlit launched and served the app locally

### Phase 3: First runtime failure

Once the app was running and a dataset was loaded, user questions triggered blocked execution.

Observed symptoms included:

- "Generated code is not valid Python"
- "Unsupported callable root: None"

### Phase 4: First hardening pass

The codebase was updated to:

- strengthen the prompt
- clean fenced or prose-wrapped code
- improve AST root extraction for chained pandas calls

This addressed syntax-wrapped outputs and valid pandas method chains.

### Phase 5: Production-stability pass

A larger stabilization pass introduced:

- dedicated `utils/prompt.py`
- dedicated `utils/code_cleaner.py`
- dedicated `utils/safe_exec.py`
- pre-execution rejection of empty code and `None`
- fallback analytics via `df.describe(include="all")`
- explicit generated-code logging

This significantly reduced full-path failures.

### Phase 6: Quality-control pass

The model was still returning trivial answers such as:

`result = df`

That output is syntactically valid but analytically weak. The project was updated again to:

- add examples to the system prompt
- explicitly forbid full-dataframe answers unless requested
- reject trivial dataframe returns before execution

### Phase 7: Current state

Current project state:

- App launches
- CSV loads
- Ollama runs
- Model responds
- Model output is cleaned
- Validation is stricter and more robust
- Unsafe or useless outputs are blocked or degraded into fallback behavior

## 12. Security Model

This project does not fully sandbox Python in an OS-level secure container. It uses application-layer restrictions to reduce risk.

Current safeguards:

- empty `__builtins__` during execution
- only `pd` and `df` exposed to exec
- AST validation before execution
- string-based forbidden pattern checks
- assignment to `result` required
- unsupported variable names blocked

Important limitation:

This is safer than executing raw model code, but it should not be treated as a formally secure sandbox for hostile adversarial code.

## 13. Reliability and Robustness Features

Current robustness features include:

- strict prompt instructions
- code fence removal
- wrapper text cleanup
- empty-code rejection
- `None` rejection
- trivial whole-dataframe rejection
- AST-based safety checks
- restricted exec environment
- fallback dataset summary when model execution fails
- generated-code logging for debugging

## 14. Known Issues

### 1. Streamlit deprecation warnings

The app currently uses `use_container_width=True`, and Streamlit warns that this should be replaced with `width="stretch"` before the removal date.

This is not a runtime failure, but it should be cleaned up.

### 2. `phi3:mini` quality limits

`phi3:mini` is lightweight and local, but it is still a small model. It can produce:

- weak reasoning
- generic results
- trivial answers
- suboptimal pandas expressions

### 3. Fallback can hide query failure

The fallback prevents crashes, which is useful in demos, but it can sometimes conceal the fact that the model did not actually answer the question correctly.

### 4. Validator remains intentionally restrictive

Some legitimate pandas expressions may still be blocked if they use constructs outside the current allowed AST set.

## 15. Operating Instructions

### Install dependencies

```bash
cd /home/bharath20/supply-chain-ai-copilot
pip install -r requirements.txt
```

### Ensure Ollama is installed

The Python package alone is not enough. The actual Ollama runtime/CLI must also be installed.

### Pull the model

```bash
ollama pull phi3:mini
```

### Start Ollama if needed

If `ollama serve` reports `address already in use`, that usually means Ollama is already running.

### Run the app

```bash
streamlit run app.py
```

### Open the app

Use the local URL printed by Streamlit, for example:

- `http://localhost:8501`
- `http://localhost:8503`

## 16. Recommended Test Queries

Use these to validate the pipeline:

- `Average shipping delay?`
- `Warehouse with highest delay?`
- `Total quantity shipped?`
- `Product with highest quantity?`
- `Which carrier handles the most orders?`

## 17. Troubleshooting Guide

### Problem: `ollama: command not found`

Cause:

- Ollama Python package is installed, but the Ollama runtime/CLI is not installed

Fix:

- install Ollama runtime

### Problem: `Failed to connect to Ollama`

Cause:

- Ollama server not running or not accessible on default host

Fix:

- start Ollama or verify port `11434`

### Problem: `Generated code is not valid Python`

Cause:

- model returned markdown, explanation text, or malformed code

Fix:

- cleaner now strips wrappers, but prompt tuning may still be needed for difficult questions

### Problem: `Unsupported callable root: None`

Cause:

- validator encountered an unsupported or malformed call shape

Fix:

- root extraction logic was improved for chained pandas calls

### Problem: Answer is just the whole table

Cause:

- model returned `result = df`

Fix:

- the current build explicitly rejects trivial full-dataframe answers

## 18. Design Decisions and Rationale

### Why local-first?

- protects data privacy
- avoids recurring API costs
- works offline

### Why pandas execution instead of direct LLM answers?

- deterministic analytics
- easier debugging
- result traceability via generated code

### Why `phi3:mini`?

- relatively small model footprint
- practical on lower-resource machines
- good enough for lightweight code generation with prompt constraints

### Why fallback analytics?

- keeps demos alive
- prevents total UX failure on bad model output

## 19. Future Improvements

Recommended next upgrades:

- replace `use_container_width=True` with `width="stretch"`
- add query-type templates before calling the LLM
- add unit tests for validator, cleaner, and fallback behavior
- add structured logging instead of `print`
- distinguish "fallback used" from "successful answer" more clearly in the UI
- support model selection in sidebar
- add prompt and generated-code trace panel for debugging
- add caching where safe

## 20. Verification Status

Verified during the repair session:

- updated Python files compile
- code-cleaning logic works for fenced and prose-wrapped outputs
- validator accepts representative pandas method chains
- trivial `result = df` output is blocked
- targeted expression such as:

```python
result = df.loc[df['Quantity'].idxmax(), 'Product']
```

executes successfully under the current rules

Not fully verified in an automated end-to-end test harness:

- full live-query coverage against the running local Ollama server for many natural-language question variants

## 21. Documentation Limitations

This document is intentionally detailed, but it has two important limits:

1. The folder is not a git repository, so a true historical commit timeline could not be extracted.
2. Some parts of the project story are inferred from the current code and observed debugging session rather than preserved development history.

## 22. Current Bottom Line

The project is now a functioning local AI analytics demo with meaningful hardening around weak local model output. Its main architecture is sound:

- local inference
- schema-based prompting
- pandas execution
- validation before execution
- visualization after execution

The current risk is no longer basic startup failure. The main remaining challenge is model quality and query reliability, which is expected when using a lightweight local model such as `phi3:mini`.
