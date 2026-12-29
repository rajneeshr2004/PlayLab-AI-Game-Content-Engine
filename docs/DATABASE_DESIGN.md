# Database design

The initial schema is created by SQLAlchemy metadata on startup. SQLite is the default. Existing schemas are not automatically migrated.

```mermaid
erDiagram
  GAMES ||--o{ FAILURES : has
  GAMES ||--o{ SESSIONS : receives
  SESSIONS ||--o{ EVENTS : records
  SESSIONS ||--o| RATINGS : receives
```

Games use UUID strings as primary keys. family_id and version identify a revision family, while parent_id records the predecessor. Brief, content, validation, evaluation, provenance and review are JSON columns. Status and family_id are indexed. Failures reference games and record category, severity, method and remediation. Sessions reference games and contain an anonymous player identifier and demo flag. Events reference sessions and contain a JSON payload. Ratings reference sessions with a unique constraint. Experiments store paired results as JSON. Timestamps are UTC ISO strings. The schema keeps content in JSON to simplify version snapshots.
