# Architecture

The React application calls a FastAPI modular monolith through the Vite development proxy. The API owns game lifecycle transitions and persists records through SQLAlchemy. The generation service selects either the curated demo provider or the OpenAI provider. Both produce the same Pydantic content shape.

```mermaid
sequenceDiagram
  participant A as Administrator
  participant API as FastAPI
  participant G as Provider
  participant DB as SQLite
  A->>API: Generate brief
  API->>G: Structured generation and judgment
  API->>API: Deterministic validation
  API->>DB: Save draft and provenance
  A->>API: Approve with fact-check note
  A->>API: Publish
  API->>DB: Mark published
```

Player sessions reference a published game version. Answer requests return feedback and record an answer event. Ratings and reports are stored separately. Analytics aggregate events by demo flag. Revisions create new game rows with a parent reference. Prompts are defined in backend/app/prompts.py.
