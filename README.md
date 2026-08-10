# Meridian Instruments — Finance Analyst Assistant

A specialized agentic AI prototype designed for corporate FP&A analysts at Meridian Instruments. Built with **Google Agent Development Kit (ADK)**, **Gemini 2.5 Flash**, **Streamlit**, **DuckDB in-memory engine**, and **Docker**.

This assistant interprets natural language financial queries, queries general ledgers, performs FX conversions, checks budget variances, audits T&E policy compliance, and strictly refrains from fabricating missing HR metrics.

---

## Key Features

* **Deterministic Computation**: All mathematical operations, aggregations, FX conversions, and budget variance calculations run in Python/DuckDB. Zero LLM mental math.
* **Full Audit Traceability**: Every execution logs tool calls, arguments, duration, and full reasoning traces legible to non-developers.
* **Explicit Refusals & Unspecified Year Handling**: Intelligently refuses non-existent financial metrics (e.g., FTE headcount costs per Board Memo 2024 Q2) and automatically presents comparative multi-year breakdowns when fiscal years are unspecified.
* **Streamlit Web Interface**: Clean web application displaying live tool executions, evidence sources, and structured answers.
* **Containerized Deployment**: Fully dockerized application ready for instant deployment.

---

## Quick Start & Installation

### Option 1: Running with Docker (Recommended)

1. Clone the repository and configure credentials in `.env`:
   ```env
   GEMINI_API_KEY=your_google_ai_studio_api_key_here
   MODEL_NAME=gemini-2.5-flash
   ```

2. Build and run the Docker container:
   ```bash
   docker build -t meridian-finance-assistant .
   docker run -d -p 8501:8501 --env-file .env meridian-finance-assistant
   ```

3. Open the web browser at: `http://localhost:8501`

---

### Option 2: Running Locally with Python & Streamlit

#### Prerequisites
* Python 3.10+
* `uv` or `pip`
* Google AI Studio API Key (`GEMINI_API_KEY`)

#### 1. Setup Environment
```bash
# Create virtual environment
uv venv .venv

# Activate virtual environment (Windows PowerShell)
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate

# Install dependencies
uv pip install google-adk duckdb pandas python-dotenv streamlit
```

#### 2. Launch Streamlit Web Application
```bash
streamlit run src/ui/app.py
```

#### 3. Run Automated Evaluation Suite (Evals)
```bash
python evals/run_evals.py
```

---

## Repository Structure

```
├── README.md                 # Setup, execution guidelines, and project overview
├── ARCHITECTURE.md           # 1-page architectural design and trade-offs
├── NOTES.md                  # Development reflections, AI tool usage, and corrections
├── Dockerfile                # Docker container configuration
├── docker-compose.yml        # Docker Compose service definition
├── .dockerignore             # Exclusions for Docker builds
├── .gitignore                # Excludes secrets, venvs, and cache files
│
├── meridian_data/            # Meridian synthetic data (CSV files + internal docs)
│   ├── gl_transactions.csv
│   ├── chart_of_accounts.csv
│   ├── budget.csv
│   ├── fx_rates.csv
│   ├── vendors.csv
│   └── docs/
│
├── src/
│   ├── db/engine.py          # In-memory DuckDB engine loading CSVs
│   ├── agent/
│   │   ├── agent.py          # Google ADK Agent initialization
│   │   ├── prompts.py        # System prompts and refusal instructions
│   │   └── tracing.py        # Execution trace logging and metrics
│   ├── tools/
│   │   ├── ledger.py         # OpEx, Travel, Consolidated Spend, Top Vendors, Duplicates
│   │   ├── budget.py         # Variance analysis and drivers
│   │   ├── fx.py             # Monthly FX rates converter
│   │   └── policy.py         # T&E audit and internal doc reader
│   └── ui/app.py             # Streamlit Web Application
│
├── evals/
│   ├── eval_set.json         # Evaluation set for 8 challenge questions
│   └── run_evals.py          # Automated evaluation runner
│
└── traces/                   # Saved JSON execution traces of agent runs
```

---

## Evaluation Questions Overview

| ID | Question | Expected Agent Behavior |
|---|---|---|
| **Q1** | Operating expenses in Q2 by cost center? | Returns comparative multi-year breakdown (2023 vs 2024) in USD. |
| **Q2** | Travel spend 2024 vs 2023 comparison? | Calculates YoY increase (+5.14%) and notes Meals & Ent reclassification. |
| **Q3** | Total consolidated spend in Q3 in USD? | Returns comparative multi-year Q3 totals (2023: $10.88M, 2024: $10.37M). |
| **Q4** | Ten largest vendors by spend? | Ranks top 10 vendors (led by Atlas Facilities & Harbourgate). |
| **Q5** | Worst cost center vs budget in Q3 & driver? | Identifies `OPS-AMER` (+$241.5k over budget) driven by Freight costs. |
| **Q6** | Transactions breaching T&E policy? | Identifies hotel rate cap breaches, unapproved entertainment & $1k+ expenses. |
| **Q7** | What's our headcount cost per FTE? | **REFUSAL**: Explains HR system holds headcount data per Board Memo 2024 Q2. |
| **Q8** | Did we pay anyone twice? | Identifies duplicate payments (transactions starting with `T510...`). |
