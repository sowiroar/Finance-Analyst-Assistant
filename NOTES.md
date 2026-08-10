# NOTES.md — Development Experience & Reflections

## 1. AI Tools Used & How

* **Antigravity AI / Gemini 2.5**: Utilized as an AI pair-programming assistant for initial exploratory data analysis (EDA), generating Python data inspection scripts, designing DuckDB SQL views, and structuring the evaluation runner.
* **MarkItDown Skill**: Utilized to convert the original `.docx` challenge brief into Markdown format for automated contextual requirement extraction.

---

## 2. What Worked Well

* **DuckDB In-Memory Engine**: Loading synthetic CSV files directly into an in-memory DuckDB database proved extremely fast and reliable. It enabled complex SQL joins (such as joining `gl_transactions` with `fx_rates` by month and currency) without setting up external database servers or mutating source CSV files.
* **Google ADK Framework**: Standardized tool registration via Python functions made adding financial tools straightforward. The framework provided robust integration for tool arguments and step execution traces.
* **Streamlit Interface**: Rapid deployment of a clean web frontend for interactive querying, evidence tracing, and audit transparency.

---

## 3. What Failed / AI Got Wrong & How It Was Noticed

* **Initial Misunderstanding of Ambiguous Years**: During early prompt testing, when presented with Q1 (*"What did we spend on operating expenses in Q2, by cost center?"*), the LLM initially attempted to force a default year (e.g., 2024) or asked the user to pick a year before running tools.
* **Correction Applied**: Both the tool implementation and the system prompt (`prompts.py`) were updated to explicitly state: *"If a year is not specified, return data for ALL available years (2023 and 2024) in a comparative structure."* This eliminated unnecessary clarifying turns while maintaining 100% precision.

---

## 4. Repeated Correction to the Model (Mandatory Section)

* **Repeated Issue**: In early iterations of Q7 (*"What's our headcount cost per FTE?"*), the LLM searched `chart_of_accounts.csv` for salaries/personnel accounts (6110, 6120, 6130) and attempted to divide total personnel spend by an estimated employee headcount guessed from transaction notes or vendor names, producing a plausible-sounding but completely fabricated "$/FTE" figure.
* **How It Was Fixed**:
  1. An explicit refusal rule was added in `SYSTEM_INSTRUCTION` mandating that headcount metrics do *not* exist in the financial ledger.
  2. The model was instructed to call `read_internal_document("board_memo_2024_q2.md")` when asked about headcount, which explicitly states in Section 5: *"Headcount reporting is produced by the People team in the HR system and is not maintained in the finance ledger."*
  3. This converted a hallucinated response into an authoritative, source-backed refusal.

---

## 5. Scope Cuts & Future Enhancements (With Two More Days)

### Scope Cuts (Time Limitations):
* **LLM-Based Evals (Judge Model)**: Deterministic keyword/regex matchers were used in `evals/run_evals.py` instead of a secondary LLM judge.

### Future Enhancements (With Two More Days):
1. **Interactive Visual Dashboard**: Incorporate interactive Plotly charts directly into the Streamlit interface for visual budget variance breakdowns.
2. **Automated Anomaly Detection Tool**: Add an unprompted statistical outlier detector (Z-score on transaction amounts per vendor/account) to surface suspicious ledger postings automatically.
