# PlayLab

PlayLab is an independent portfolio application for generating, reviewing and testing short interactive games. It connects structured game generation with validation, human approval, a player feed and transparent product analytics.

## What works

- Trivia and word challenges with immediate answer feedback and ratings
- Versioned generation prompts, structured parsing and a separate model judge
- Deterministic checks, review notes, approval and explicit publication
- Immutable content revisions and prompt comparisons
- Anonymous local player sessions, event analytics and a transparent feed ranking
- A fixed 24-case benchmark with CSV, JSON and Markdown exports
- A clearly labeled curated demo provider when no live model is configured

## Architecture

```mermaid
flowchart LR
  UI[React player and studio] --> API[FastAPI]
  API --> G[Generation service]
  G --> P[Demo or OpenAI provider]
  G --> V[Validation and evaluation]
  API --> DB[(SQLite / SQLAlchemy)]
  V --> DB
  DB --> R[Human review]
  R --> F[Published feed]
  F --> UI
  UI --> E[Session events]
  E --> DB
```

Python 3.11+, FastAPI, Pydantic, SQLAlchemy, SQLite, OpenAI Python SDK, React, TypeScript and Vite form a modular local application.

## Run locally

From the repository root in PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe scripts/seed_database.py
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

In a second terminal

```powershell
Set-Location frontend
npm ci
npm run dev
```

Open http://127.0.0.1:5173 . API documentation is at http://127.0.0.1:8000/docs and health at http://127.0.0.1:8000/health . On macOS or Linux use .venv/bin/python in place of the Windows interpreter path.

## Provider configuration

The example configuration selects demo mode. Demo generation uses a small curated bank and does not call an LLM or produce judge scores. Topics outside the bank use a general knowledge fallback. Word examples use topic-specific curated banks where available. V1 and V2 produce the same curated output in demo mode.

For live generation, set LLM_PROVIDER to openai and supply your own OPENAI_API_KEY in the local .env file. Set OPENAI_MODEL and OPENAI_EVAL_MODEL to models available to your account that support structured outputs. Restart the API after changes. Live generation and evaluation can incur charges. Never add .env to Git.

## Review and play

Generate a draft in Game generator. Open it in Game library or Human review, inspect validation and evaluation, edit the JSON to create a new version if needed, and record review notes. Confirm fact-checking before approval. Publish explicitly after approval. Players can browse the feed, answer questions and submit ratings. Seed games are curated examples available on first startup.

## Metrics and recommendations

Real events are displayed by default. Run `python scripts/generate_demo_data.py` to create synthetic sessions, then select Demo data in analytics. Repeated runs add more synthetic sessions. Metrics use event counts except satisfaction, which averages submitted ratings. Undefined denominators display a dash. See docs/EVALUATION_FRAMEWORK.md for definitions and limitations.

Feed ranking uses interest match, difficulty match, a judge score when available, smoothed completion, prior ratings, skips, completed games, freshness and a small stable exploration term. The formula is in backend/app/main.py. Demo games receive a neutral quality score.

## Benchmark and tests

```powershell
.\.venv\Scripts\python.exe scripts/run_benchmark.py
.\.venv\Scripts\python.exe -m pytest backend/tests -q
Set-Location frontend
npm test
npm run lint
npm run build
```

Reports are written to reports/benchmarks. Each case runs once per version. Demo results measure the pipeline only. Live scores are subjective estimates and a small benchmark cannot establish statistical significance. Optional INPUT_COST_PER_M and OUTPUT_COST_PER_M specify USD prices per million tokens for cost estimates.

## Documentation

- docs/ARCHITECTURE.md and docs/DATABASE_DESIGN.md explain the design.
- docs/API_REFERENCE.md lists the routes.
- docs/EVALUATION_FRAMEWORK.md and docs/FAILURE_TAXONOMY.md explain evaluation.
- docs/PROJECT_AND_INTERVIEW_HANDBOOK.md, .docx and .pdf contain the study handbook.
- docs/MY_PROJECT_TALK_TRACK.md provides a demonstration guide.
- reports/QA_REPORT.md records verification performed.

## Limitations

This is a local portfolio prototype. Demo content is limited, model judgments can be inconsistent, factual correctness requires human verification, and the analytics are small-sample event summaries. The interface is intended for a trusted local workspace. No deployment or player traction is claimed. Experiments are paired generation comparisons, and do not randomly assign live players to variants.

## Publication

Review the files and QA report, confirm that local configuration and database files remain excluded, and create a public repository under your own account when ready. Suggested description and topics are in docs/GITHUB_PUBLICATION.md. MIT licensed.
