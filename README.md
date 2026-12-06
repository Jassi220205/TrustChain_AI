# TrustChain AI — Self-Auditing AI Decision Engine

## Overview

TrustChain AI is an auditable AI decision-support prototype designed to make automated decisions more transparent, traceable and reviewable.

The initial implementation focuses on expense reimbursement verification. It analyses submitted claims against supporting evidence and predefined policies, then produces an **APPROVE**, **REJECT** or **REVIEW** decision.

## Problem Statement

Automated decision systems can be difficult to trust when they do not clearly explain the evidence, policy checks, conflicts or missing information behind their decisions. Without traceability and feedback mechanisms, identifying and reviewing incorrect decisions becomes difficult.

## Proposed Solution

TrustChain AI addresses this problem through an auditable decision pipeline:

1. **Evidence Processing:** Structures submitted evidence and records its source, verification status and reliability.
2. **Conflict Detection:** Identifies discrepancies between the claimed amount and supporting evidence.
3. **Policy Validation:** Checks claims against predefined reimbursement policies and required approvals.
4. **Decision Engine:** Produces APPROVE, REJECT or REVIEW decisions based on the evaluation.
5. **Confidence Scoring:** Calculates an initial heuristic confidence score.
6. **Evidence Relationship Graph:** Uses NetworkX to represent relationships between claims, evidence, sources, conflicts and decisions.
7. **Audit Trail:** Stores machine-readable JSON decision records and uses SHA-256 hash chaining to help detect record modifications.
8. **Outcome Feedback:** Records reference outcomes in SQLite and provides basic historical confidence estimates.
9. **Interactive Dashboard:** Provides a Streamlit interface to analyse claims, inspect evidence, view audit records and submit feedback.

## Technology Stack

- Python
- Streamlit
- Pandas
- NetworkX
- Plotly
- SQLite
- JSON
- SHA-256
- unittest

## Project Structure

```text
TrustChain-AI/
├── engine/
│   ├── decision_engine.py
│   ├── evidence_processor.py
│   ├── conflict_detector.py
│   ├── confidence_engine.py
│   ├── policy_validator.py
│   └── error_attribution.py
├── audit/
│   ├── evidence_graph.py
│   └── trace_generator.py
├── feedback/
│   ├── outcome_tracker.py
│   └── confidence_updater.py
├── database/
├── data/
├── tests/
│   └── test_engine.py
├── app.py
├── requirements.txt
└── README.md
```

## Installation and Execution

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd TrustChain-AI
```

2. Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run the application:

```bash
streamlit run app.py
```

5. Run automated tests:

```bash
python -m unittest discover -s tests -v
```

## Current Implementation Status

The MVP includes a functioning decision engine, evidence relationship graph, audit trace generation, feedback storage, basic confidence calibration and an interactive Streamlit dashboard.

Five automated decision-engine tests currently pass.

## Current Limitations

- Evidence is entered manually; automated receipt extraction is not implemented.
- Confidence scoring is heuristic and is not a calibrated probability.
- Feedback comparison uses simplified exact-label matching.
- Hash chaining is tamper-evident but does not provide immutable storage.
- The current prototype has not been validated for production reimbursement decisions.

## Future Scope

- Automated document and receipt extraction.
- More robust confidence calibration.
- Improved human-review feedback evaluation.
- Stronger audit-log security.
- Expanded testing and performance evaluation.
- Support for additional decision-making domains.

**TrustChain AI — Making AI decisions traceable, explainable and auditable.**
