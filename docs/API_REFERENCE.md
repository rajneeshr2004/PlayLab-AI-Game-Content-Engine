# API reference

FastAPI exposes the interactive OpenAPI schema at /docs and JSON at /openapi.json. All routes below except health use /api/v1.

| Method | Path | Purpose |
|---|---|---|
| GET | /health | Health check |
| GET | /status | Provider and formats |
| POST | /games/generate | Create a draft from a brief |
| GET | /games | List games with offset and limit |
| GET | /games/{id} | Inspect a game |
| POST | /games/{id}/evaluate | Revalidate and evaluate, returning to draft |
| POST | /games/{id}/edit | Create an edited revision |
| POST | /games/{id}/iterate | Generate a revision from review notes |
| POST | /games/{id}/approve | Approve a validated draft with fact-check confirmation |
| POST | /games/{id}/reject | Record rejection notes |
| POST | /games/{id}/publish | Publish an approved game |
| GET | /feed | Rank published games by preferences |
| POST | /sessions | Create a player session |
| POST | /sessions/{id}/events | Record an interaction |
| POST | /sessions/{id}/answer | Check an answer and record it |
| POST | /sessions/{id}/complete | Complete a session |
| POST | /feedback | Save a rating and optional report |
| GET | /analytics/overview | Aggregate real or demo events |
| GET | /analytics/failures | List recorded failures |
| GET | /prompts | List prompt templates |
| GET | /prompts/{version} | Inspect a prompt |
| GET, POST | /experiments | List or run paired comparisons |

Use /health without the prefix. Validation errors return 422, missing records 404, invalid lifecycle transitions 409 and provider failures 502.
