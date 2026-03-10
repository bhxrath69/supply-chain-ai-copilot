# Supply Chain AI Copilot (Local Edition)

Local AI analyst for shipment-order CSV files. The application runs entirely on a laptop using pandas for execution, Streamlit for the UI, Plotly for charts, and Ollama with `phi3:mini` for low-latency natural language to pandas query generation.

## Project Overview

The system is designed for supply chain managers who need quick answers from shipment data without sending records to a cloud service. A user asks a question in plain English, the local LLM translates that question into pandas code using only dataset schema metadata, pandas executes the analysis, and the app renders the answer with an automatic chart when useful.

## Architecture

```text
User Question
    |
    v
Local LLM via Ollama (phi3:mini)
    |
    |  prompt contains only column names, dtypes, and small sample values
    v
Generated pandas code
    |
    v
Restricted local execution against DataFrame
    |
    v
Result table / scalar / grouped output
    |
    v
Automatic Plotly visualization
```

## Project Structure

```text
supply-chain-ai-copilot/
├── app.py
├── data_processor.py
├── local_ai_agent.py
├── visualization.py
├── data/
│   └── orders.csv
├── requirements.txt
└── README.md
```

## Key Design Choices

- Fully local runtime with Ollama and open-source `phi3:mini`
- Low-latency architecture with one LLM call per question
- No dataset rows sent to the model beyond lightweight schema hints
- Pandas performs all computation
- Generated code must assign the answer to `result`
- Code is validated before execution to block imports and unsafe access
- Visualization is rule-based and does not call the LLM

## Setup

1. Install Python dependencies:

```bash
pip install -r requirements.txt
```

2. Pull the local model:

```bash
ollama pull phi3:mini
```

3. Start the Streamlit app:

```bash
streamlit run app.py
```

## Usage

- Launch the app.
- Upload a shipment CSV or use the included sample dataset.
- Ask questions in natural language.
- Review the answer, generated pandas code, and auto-created chart.

## Example Questions

- Which warehouse has the highest shipping delay?
- What is the average delay per warehouse?
- Which product ships fastest?
- Which orders were delayed more than 3 days?
- Show total quantity shipped by warehouse.
- Which carrier handles the most orders?

## Data Processing

When a CSV is loaded, the app:

- Parses `Order_Date` and `Ship_Date` as datetimes
- Computes `Processing_Time = Ship_Date - Order_Date` in days
- Sets `Shipping_Delay = Processing_Time`

The logic is dynamic and does not depend on hardcoded business values from the sample dataset.

## Performance Notes

- Keep prompts short for lower latency
- Use `phi3:mini` as the default model for 8-16 GB RAM laptops
- Avoid agent loops and multi-step planning
- Execute exactly one LLM request per user question

## Limitations

- LLM-generated pandas queries may be imperfect for ambiguous questions
- Unsafe or unsupported generated code is blocked instead of executed
- Very large CSV files may slow down pandas operations on lower-end laptops
- Automatic charts are heuristic-based and may not always pick the ideal visual

## Recommended Local Workflow

```bash
cd supply-chain-ai-copilot
pip install -r requirements.txt
ollama pull phi3:mini
streamlit run app.py
```
