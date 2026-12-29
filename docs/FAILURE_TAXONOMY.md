# Failure taxonomy

The engine defines categories for INVALID_SCHEMA, INVALID_JSON, INCORRECT_ANSWER, AMBIGUOUS_QUESTION, DUPLICATE_CONTENT, DIFFICULTY_MISMATCH, LOW_INTEREST_RELEVANCE, POOR_INSTRUCTIONS, LOW_PLAYABILITY, FACTUAL_UNCERTAINTY, UNSAFE_CONTENT, LOW_PLAYER_ENJOYMENT, HIGH_ABANDONMENT, LOW_COMPLETION, HIGH_LATENCY and HIGH_GENERATION_COST.

Deterministic validation records hard failures for structural problems. The live judge may flag advisory categories. A failure record includes the game ID, version, prompt version, category, severity, explanation, method, timestamp and remediation. Provider failures are recorded without a game ID when no draft exists and return a generation error to the caller. Cross-game overlap creates an advisory duplicate warning. The taxonomy also names behavioural and cost categories for future automated detection. They are not automatically assigned by the current analytics service.

A repeated option is classified as AMBIGUOUS_QUESTION. A scrambled word with a different letter count is INVALID_SCHEMA. A reviewer should inspect the content and create a revised version.
