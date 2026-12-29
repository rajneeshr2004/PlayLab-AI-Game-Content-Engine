# Evaluation framework

## Layers

Pydantic parses the content structure. Deterministic checks enforce format counts, distinct options and questions, matching letter counts for word scrambles, and non-revealing hints. A passing structural check cannot establish factual correctness.

The live judge scores relevance 15%, clarity 15%, playability 20%, correctness 20%, originality 10%, difficulty 10% and safety 10%. Each dimension ranges from 0 to 100. The weighted sum is an estimate. Demo mode returns no judge score. Human reviewers must fact-check before approval and explicitly publish.

## Metrics

| Metric | Calculation |
|---|---|
| Completion | completed events / started events × 100 |
| Start | started events / impressions × 100 |
| Skip | skipped events / impressions × 100 |
| Accuracy | correct answers / answered questions × 100 |
| Duration | sum of completed duration / completed events |
| Satisfaction | sum of ratings / ratings submitted |
| Replay | completed events marked replay / completed events × 100 |
| Abandonment | abandoned events / started events × 100 |

Zero denominators return null. Events are client-reported and may be incomplete when a browser closes. Replays are supported in the event schema but the current interface does not explicitly mark replay sessions. Demo sessions are excluded by default.

## Benchmark

The 24 fixed cases are paired across V1 and V2. The runner records structural results, duplicate fingerprints, category frequencies, latency, available token usage and optional estimated cost. The duplicate indicator compares normalized serialized content within each version, so later occurrences count as duplicates. Reports include model and prompt text. Live judge scores are subjective. One run per case is insufficient for claims of statistical significance.

## Feed ranking

The rank adds 3 for an interest match, 2 for a difficulty match, quality on a 0–1 scale, 0.3 times smoothed completion, 0.4 times the player's normalized rating, a freshness term and a stable exploration value from 0 to 0.1. It subtracts 2 for a completed game and 0.5 for a skipped game. Missing ratings contribute zero. Demo sessions are excluded from ranking.

## Duplicate warnings

New versions are compared with other game families using normalized question text or word solutions. At least 80% Jaccard overlap creates an advisory warning and a failure record. A reviewer should inspect it before approval. Exact duplicates within a game are hard failures.

## Behaviour findings

When a game has at least five real starts, the failure dashboard flags completion below 50% or abandonment above 40%. At least five ratings with a mean below 3 trigger a low enjoyment finding. These thresholds are exploratory and do not establish statistical significance. Iteration adds available findings to the administrator's revision brief.
