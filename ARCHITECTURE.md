# ARCHITECTURE.md — System Design & Agentic Rationale

## 1. Architectural Philosophy

Keyrus's agentic guidelines state: **"Autonomy is a cost, not a feature. Use the least that answers the question."**

This prototype implements a **Single-Agent Multi-Tool Architecture** built on **Google Agent Development Kit (ADK)** using **Gemini 2.5 Flash**, backed by an **In-Memory DuckDB Engine**.

A multi-agent supervisor/coordinator hierarchy (e.g., Planner -> Worker -> Reviewer) was deliberately omitted. In financial FP&A workloads, multi-agent cascading introduces unnecessary LLM latency, higher token consumption, and risk of inter-agent hallucination propagation without providing real accuracy gains over clean, deterministic tool design.

---

## 2. Where Control Flow is Deterministic vs. Model-Driven

```
┌─────────────────────────────────────────────────────────────┐
│                       USER QUERY                            │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 ADK AGENT (Gemini Flash)                    │
│   • Natural language query understanding                    │
│   • Tool selection & parameter extraction                   │
│   • Refusal / Unspecified year handling logic               │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼  (Tool Invocations)
┌─────────────────────────────────────────────────────────────┐
│               DETERMINISTIC PYTHON / DUCKDB TOOLS           │
│   • In-Memory SQL Aggregations & Joins (DuckDB Engine)     │
│   • Currency FX Conversion (Monthly table lookup)           │
│   • Budget Variance Analysis & Driver Breakdown             │
│   • T&E Policy Auditing & Document Search                   │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼  (Exact Numerical Results)
┌─────────────────────────────────────────────────────────────┐
│                 AGENT RESPONSE SYNTHESIS                    │
│   • Synthesizes findings with full citations & evidence     │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 STREAMLIT WEB INTERFACE                     │
│   • Renders structured output, tool traces, & sources       │
└─────────────────────────────────────────────────────────────┘
```

### Deterministic Code (Python & DuckDB Engine)

* **All Arithmetic & Aggregations**: 100% of sums, variances, percentages, and rankings are calculated strictly inside Python/DuckDB. The LLM is prohibited from calculating numbers mentally.
* **Currency Normalization**: FX rate lookup per transaction month is hardcoded against `fx_rates.csv`.
* **Policy Threshold Checking**: Lodging night rate caps ($275 Tier 1, $190 elsewhere), $500 entertainment limits, and $1,000 pre-approval rules are audited deterministically.
* **Duplicate Detection**: SQL join matching identical vendor, amount, currency, and date proximity <= 30 days.

### Model-Driven Decision Making (LLM)

* **Intent Recognition**: Mapping open-ended analyst questions to the correct tool function calls.
* **Refusal & Ambiguity Judgment**: Recognizing when a metric is missing from financial ledgers (e.g. FTE headcount) or when a time period is unspecified (multi-year comparative breakdown).
* **Synthesis & Narrative Context**: Explaining the financial *why* (e.g. connecting Line 3 tooling failure to Americas freight variance per Board Memo 2024 Q2).

---

## 3. Tool Design Principles

Instead of creating a monolithic `execute_arbitrary_sql` tool (which violates *"Tools are small and boring"*), modular, domain-specific tools were exposed with typed signatures:

1. `get_operating_expenses_q2(year)`: Aggregates OpEx by cost center; handles multi-year default.
2. `compare_travel_spend(start_year, end_year)`: YoY travel analysis with accounting reclassification notes.
3. `get_consolidated_spend_q3(year)`: Total Q3 consolidated spend across entities in USD.
4. `get_top_vendors(limit, year)`: Vendor ranking by net spend.
5. `analyze_budget_variance(quarter, year)`: Budget vs actuals variance & driver analysis.
6. `audit_te_policy_breaches()`: Multi-rule T&E compliance auditor.
7. `check_duplicate_payments()`: Duplicate invoice detector.
8. `read_internal_document(document_name)`: Full-text internal document reader.

---

## 4. Safety & Cost Management

* **Infinite Loop Ceiling**: The ADK runner handles execution max steps to prevent runaway tool loops.
* **Zero Plausible Hallucinations**: Prompt instructions strictly mandate refusing questions lacking supporting data (Q7 Headcount/FTE), avoiding false confidence.
* **Containerized Deployment**: Streamlit interface packaged in Docker for isolated, reproducible execution.
