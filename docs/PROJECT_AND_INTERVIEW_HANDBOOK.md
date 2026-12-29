# PlayLab
## Complete Project Understanding & Technical Interview Handbook
Independent portfolio project | Study edition

PlayLab connects game generation with validation, human review, player feedback and measured iteration. This handbook explains the running local prototype and the evidence it can support.

## Study guide
Pages 2–5 explain the product, architecture, evaluation, analytics and operation. Pages 6–15 contain 60 interview questions grouped by subject. Read the implementation references alongside each chapter and practise explaining the examples in your own words.

## Evidence boundary
The included benchmark uses a curated demo provider. It verifies the pipeline and reports duplicate output. It provides no evidence that either prompt improves a live model. Run a live benchmark with an authorized API key before making model-performance claims.

<!-- page -->

# Product and architecture
## 1. Project overview
PlayLab is a local workspace for creating short trivia and word games. A content administrator generates a draft, inspects checks and approves publication. A player browses published challenges, answers items and rates the experience. The application connects those activities in one traceable lifecycle.

## 2. Business problem and product thinking
A content feed needs variety and a steady supply of playable material. Manual authoring takes time. Raw model output can contain repeated options, incorrect answers or unclear instructions. Review and measured feedback help identify what to improve. A useful content engine tracks the decisions around each game.

## 3. System architecture
React and TypeScript render the player and studio views. FastAPI handles requests. Pydantic defines the data shape. SQLAlchemy stores version snapshots and events in SQLite. The generation service selects a demo or OpenAI provider.

Player and studio → FastAPI → generation and validation → SQLite
SQLite → published feed and analytics → player and studio

## 4. End-to-end flow
A brief specifies topic, audience, format and difficulty. The provider returns content. Validation checks structure, and the live judge estimates quality. A person reviews the draft and explicitly publishes it after approval. Player answers and ratings become events. An administrator can create a revised version using review feedback.

## Architecture at a glance
```text
React player and studio → FastAPI → generation service
                               → validation and judge
                               → SQLAlchemy → SQLite
SQLite → published feed and event summaries → React
```

<!-- page -->

# LLM engineering and evaluation
## 5. LLM engineering
A language model predicts likely next tokens from context. A system prompt supplies instructions, while a brief supplies the requested topic and format. prompts.py holds V1 and V2. V1 requests a playable game briefly. V2 specifies counts, clarity, difficulty and explanations. engine.py sends the brief and parses the response into Content.

Tokens are pieces of text used for model processing and usage accounting. A context window limits how much text a model can consider. Temperature can affect sampling where supported. Hallucinations are plausible unsupported statements. PlayLab does not treat model output as verified fact.

Embeddings represent text as vectors. Similarity between vectors can help find related content. This prototype uses exact normalized comparisons and benchmark fingerprints, not an embedding index. A future version could compare vectors and ask reviewers to inspect close matches.

## 6. Evaluation framework
validate in engine.py checks counts, duplicate options, repeated questions, scramble letters and hints. A scramble with ZZZZ for MICROSCOPE fails. A well-formed trivia question can pass structure while still having a false answer. Human fact-checking remains necessary.

The live judge scores seven dimensions from 0 to 100. Relevance and clarity each weigh 15%, playability and correctness each 20%, and originality, difficulty and safety each 10%. The weighted result is an estimate. Demo mode returns no score. Approval requires a passing validation and a human fact-check confirmation.

## A concrete check
```python
Counter(w.scramble.upper()) == Counter(w.solution.upper())
```
MICROSCOPE and its rearranged letters pass this check. ZZZZ fails. A passing scramble still needs a meaningful clue.

## Judge weights
Relevance 15 | Clarity 15 | Playability 20 | Correctness 20
Originality 10 | Difficulty 10 | Safety 10

<!-- page -->

# Evidence and iteration
## 7. Failure analysis and improvement
V2 adds explicit constraints that V1 omits. scripts/run_benchmark.py runs both versions over the same 24 cases and exports JSON, CSV and Markdown. Compare pass rates, duplicate frequency, latency and live judge estimates when available. Demo outputs are curated and identical across versions. A difference in live scores needs repeated observations before a strong conclusion.

## 8. Player behaviour and analytics
An impression records a displayed card. A start records entry into play. Completion rate is completed events divided by starts times 100. Start and skip rates use impressions as their denominator. Accuracy uses correct answers divided by answered items. Abandonment uses starts. Average duration divides completed duration by completions. Satisfaction averages submitted ratings. Replay rate uses completed sessions marked replay.

For example, 6 completions from 10 starts is 60%. This is illustrative arithmetic. A zero denominator is undefined and appears as a dash. Demo sessions are separately marked and excluded by default.

## 9. Feedback and iteration
A reviewer can enter notes and request an iteration. The new game points to its parent and retains its prompt version. Edited content also creates a new row. Review the new version before publication. Studio comparisons run both prompts on the same brief. They do not randomly assign players to versions.

## 10. Backend and database
FastAPI maps routes to Python functions. Pydantic parses request bodies. SQLAlchemy maps games, failures, sessions, events and ratings to tables. A session references a game; events reference a session. The initial schema is created at startup. Existing databases need migrations for future schema changes.

## Database relationships
```text
Game 1 → many Failures
Game 1 → many Sessions → many Events
                      → zero or one Rating
```

<!-- page -->

# Operation and limitations
## 11. Frontend
main.tsx holds the React views and local state. api.ts sends requests through the Vite proxy. The player receives questions without answers, submits a choice and sees feedback. Studio pages show drafts, validation, review actions and charts. Responsive CSS adapts the navigation and cards for smaller screens.

## 12. Installation and execution
Create a virtual environment with python -m venv .venv. Install backend/requirements.txt using the environment's Python. Copy .env.example to .env. Run python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 from the root using that interpreter. In frontend, run npm ci and npm run dev. Open http://127.0.0.1:5173. Seed data is created on startup.

Run python -m pytest backend/tests and python scripts/run_benchmark.py from the root. In frontend run npm test and npm run build. To use a live model, configure LLM_PROVIDER and OPENAI_API_KEY in .env, choose available structured-output models and restart the API.

## 13. Limitations and future work
A model can hallucinate. A judge may share biases with the generator. The demo bank is small and cannot establish prompt quality. Event counts can miss browser closures. Future work includes independently verified facts, repeated benchmark runs, richer recommendation signals and randomized experiments.

## 15. Explain the project
Thirty seconds: PlayLab is a local game content engine. It generates structured drafts, checks them, routes them through human review and records player feedback. I can demonstrate the lifecycle and show the demo benchmark. Live model improvement remains unmeasured until a real run.

Demo sequence: Generate a draft, inspect validation, review and publish it, play it, then inspect analytics. Explain the measured result and limitations using the QA and benchmark reports.

## Glossary
A schema describes data shape. A prompt supplies instructions. A version identifies a snapshot. An event records an interaction. A denominator is the population used to calculate a rate.

## Quick commands
```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests -q
.\.venv\Scripts\python.exe scripts/run_benchmark.py
cd frontend
npm test
npm run build
```

<!-- page -->

# Product and problem understanding
## 14. Technical interview questions and answers

## 1. What is PlayLab?
PlayLab is a local content engine that turns a brief into a playable game draft, checks it and supports review before publication. The player feed and analytics close the loop.

In simpler terms: Think of it as a small game studio with a review desk.

## 2. What problem does it solve?
A feed needs a steady supply of varied games. Generating text quickly can introduce ambiguous answers or poor instructions. PlayLab tracks quality checks and feedback around each draft.

In simpler terms: It helps a team produce games and decide which ones are ready.

## 3. Why not just use ChatGPT?
A chat can produce questions, but the application needs a predictable structure, stored versions and review states. PlayLab uses Content in schemas.py to define the shape and keeps a record of decisions.

In simpler terms: The app supplies the workflow around the model.

## 4. Who uses it?
Players browse published games, answer items and leave ratings. Administrators generate drafts, inspect evaluation details and approve or reject them. Both views use the same local API.

In simpler terms: Players play and administrators curate.

## 5. What is the end-to-end flow?
A brief goes to the provider, then structural checks and evaluation run. The draft is stored for human review. After approval and publication, sessions and feedback are recorded.

In simpler terms: Generate, check, review, publish, play and learn.

## 6. What is a content engine?
A content engine manages the lifecycle of content beyond its creation. PlayLab keeps provenance, versions, review decisions and player events so later changes can be traced.

In simpler terms: It is the system that manages games from idea to feedback.

<!-- page -->

# LLM fundamentals

## 7. How does an LLM generate text?
A language model estimates a distribution for the next token based on the preceding context. Repeated predictions produce a response. The resulting text can sound plausible without being true.

In simpler terms: It predicts pieces of text one at a time.

## 8. What is prompt engineering?
Prompt engineering is the practice of designing instructions and examples for a model task. PlayLab compares a short baseline with a detailed template covering game structure and clarity.

In simpler terms: It is making the task instructions more precise.

## 9. What is prompt versioning?
Versioning assigns stable identifiers to different instruction templates. prompts.py stores v1 and v2, and generation provenance stores the selected text. That makes comparisons and later inspection possible.

In simpler terms: It lets you identify which instructions produced a game.

## 10. Why use structured JSON?
The frontend needs predictable fields such as questions and options. Pydantic models describe those fields, and the live provider requests a parsed response. Structural validity still leaves factual accuracy to review.

In simpler terms: A predictable shape lets the app use the response.

## 11. What are temperature and tokens?
Tokens are units of text processed by a model. Temperature can affect sampling on models that support it. PlayLab uses provider defaults and records available token usage rather than setting temperature.

In simpler terms: Tokens measure text processing and temperature can change variation.

## 12. What is hallucination?
A hallucination is an unsupported or incorrect model claim presented as plausible text. A trivia answer can be wrong while its JSON is valid. Human fact-checking is required before approval.

In simpler terms: A confident answer can still be false.

<!-- page -->

# NLP and evaluation

## 13. What are embeddings?
An embedding is a numeric vector representing aspects of an input. Comparing vectors can help retrieve semantically related text. PlayLab discusses this as future work and currently uses exact normalized comparisons.

In simpler terms: An embedding is a numeric representation of text.

## 14. Why use semantic similarity?
Two questions can ask the same thing using different words. Vector similarity could identify such candidates for review. The benchmark currently compares serialized fingerprints, so paraphrases may be missed.

In simpler terms: It could find repeated ideas phrased differently.

## 15. What role did DeBERTa and BGE play in prior work?
DeBERTa is a transformer family often used for language understanding. BGE refers to embedding models used for retrieval and similarity. Describe only the tasks you actually performed in your internship and verify the model names from your own records.

In simpler terms: One can support text classification and the other text similarity.

## 16. How would you reduce repetition?
First compare exact normalized content and inspect duplicate rates. For paraphrases, add a retrieval step over embeddings and review close matches. Vary briefs and sample multiple topics while measuring diversity.

In simpler terms: Check for repeated ideas before accepting new games.

## 17. How do you evaluate game quality?
PlayLab combines structural validation, a live model judgment when configured and human review. Each layer answers a different question. A pass on structure cannot verify the facts in a question.

In simpler terms: Check the shape, estimate quality and ask a person to review.

## 18. What is deterministic validation?
A deterministic check produces the same result for the same input. validate in engine.py checks item counts, distinct options and scramble letters. A mismatch is stored as a hard failure.

In simpler terms: The same rules always catch the same structural error.

<!-- page -->

# Evaluation and failure detection

## 19. What is LLM-as-a-Judge?
A separate model call scores dimensions such as clarity and playability using a rubric. PlayLab calculates a weighted score from those dimensions. The score is a subjective estimate that needs human calibration.

In simpler terms: A model reviews the draft using a scoring guide.

## 20. Why can a model judge be wrong?
The judge can share the generator's blind spots and may score the same text differently on another run. Independent references and human checks can expose errors. A high score alone does not establish correctness.

In simpler terms: The reviewer model can make mistakes too.

## 21. What is a failure taxonomy?
A taxonomy gives recurring problems consistent names. engine.py lists categories such as INVALID_SCHEMA and AMBIGUOUS_QUESTION. Failure records include the game version, detection method and a remediation suggestion.

In simpler terms: It is a shared vocabulary for problems.

## 22. How do you detect ambiguity?
Duplicate options are caught deterministically, but distinct options can still both be defensible. The live judge can flag ambiguity and a reviewer can inspect the question. A factual source may be needed to decide.

In simpler terms: Some ambiguity needs human judgment.

## 23. How do you validate answers?
A trivia answer is stored as an index from zero to three, and the schema constrains its range. Word validation compares letter counts between the scramble and solution. Neither check proves a clue is accurate.

In simpler terms: Check the answer structure, then verify its meaning.

## 24. How do you measure relevance?
The live judge receives both the brief and content and scores relevance. The score contributes 15% to the weighted estimate. Demo mode has no live relevance score and its fallback topics can be limited.

In simpler terms: Compare the game with the requested topic.

<!-- page -->

# Experimentation and improvement

## 25. How do you handle factual uncertainty?
Trivia includes a source note field and approval requires a fact-check confirmation. A human should independently verify factual claims and revise uncertain items. Demo notes are reminders rather than verified citations.

In simpler terms: Verify uncertain facts before publishing.

## 26. When should a game be published?
The API requires hard validation to pass and a reviewer to confirm fact-checking. Approval changes the draft status, and a separate publish action makes it available in the feed. Revisions start as drafts.

In simpler terms: A person approves a passing draft before publication.

## 27. How do V1 and V2 differ?
V1 gives a brief request for a playable game. V2 specifies counts, distinct options, explanations, audience alignment and checks. The templates are stored in prompts.py and their exact text is recorded with generation.

In simpler terms: V2 gives more explicit instructions.

## 28. How do you prove V2 is better?
Run both prompts on the same fixed cases and compare validation, duplicates, latency and live judge scores. Repeat runs and examine uncertainty before claiming improvement. The included demo benchmark cannot prove a model improvement.

In simpler terms: Use comparable evidence and avoid conclusions from demo output.

## 29. What is a benchmark dataset?
The fixed cases in data/evaluation_cases describe topics, audiences, difficulty and formats. The runner executes each case once for each prompt. Keeping cases fixed makes the comparison easier to reproduce.

In simpler terms: It is a consistent set of test briefs.

## 30. Why use the same inputs?
Different topics can vary in difficulty, so changing cases would confound the prompt comparison. Paired inputs reduce that source of variation. Model sampling can still introduce differences between runs.

In simpler terms: Keep the task constant when comparing instructions.

<!-- page -->

# Experimentation and metrics

## 31. What is an A/B test?
An A/B test assigns comparable units to variants and measures a defined outcome. The studio comparison runs paired generation briefs, which is a different experiment. A future player test would need randomized assignment and a chosen metric.

In simpler terms: Compare variants fairly using a planned outcome.

## 32. How do you handle small samples?
Report counts and avoid claiming significance from a small difference. Inspect individual cases and collect more observations where practical. The included report has one run per case and version.

In simpler terms: Small samples make estimates uncertain.

## 33. How should you interpret judge scores?
Scores summarize a model's rubric-based assessment. The weighted total combines dimensions with fixed weights, so inspect the components as well. Human review and factual checks remain important.

In simpler terms: Treat the score as an opinion with a rubric.

## 34. How would you reduce cost?
Measure input and output tokens and record model prices before estimating cost. Shorter prompts and fewer unnecessary calls can help. PlayLab supports optional per-million-token prices for benchmark estimates.

In simpler terms: Measure usage, then reduce waste.

## 35. How would you reduce latency?
Measure generation and judgment time first. A smaller model or fewer sequential calls may help, depending on quality requirements. The current provenance records total generation and evaluation latency.

In simpler terms: Find the slow stage before changing the pipeline.

## 36. How is completion rate calculated?
Divide completed events by started events and multiply by 100. Six completions from ten starts gives 60%. Missing starts or duplicate events can distort the result.

In simpler terms: Completion is the share of starts that finish.

<!-- page -->

# Player analytics

## 37. How do start and completion rates differ?
Start rate divides starts by impressions. Completion rate divides completions by starts. The first describes interest after seeing a card, while the second describes follow-through after starting.

In simpler terms: One measures starting and the other finishing.

## 38. What is abandonment?
An abandonment event indicates a player left during a game. The current interface records it when navigating away from play. Browser closure may omit the event, so the rate can be understated.

In simpler terms: It is leaving after starting a game.

## 39. How would you identify underperformance?
Look for low completion or satisfaction alongside the number of sessions. Inspect reports and the content itself before deciding on a revision. The current overview aggregates events and does not provide a per-game statistical test.

In simpler terms: Look for weak signals and investigate their cause.

## 40. Which signals should influence content?
Interests and difficulty help rank the feed, and completed games receive a penalty to reduce repetition. The feed incorporates prior ratings and skips for the player, alongside smoothed completion. These are simple heuristic signals and can be noisy.

In simpler terms: Use preferences and observed behaviour with care.

## 41. How do you avoid misleading metrics?
Keep denominators explicit and separate synthetic sessions from real ones. Show undefined values when there are no observations. Remember that client events can be missing or repeated.

In simpler terms: Explain what was counted and what may be missing.

## 42. Why FastAPI?
FastAPI maps typed Python functions to HTTP routes and generates OpenAPI documentation. Pydantic models validate request bodies. main.py uses dependency injection to supply a database session.

In simpler terms: It makes typed APIs straightforward to build.

<!-- page -->

# Architecture and implementation

## 43. Why React?
React represents the interface as components driven by state. In main.tsx, state tracks the current game, answer and review selection. TypeScript helps keep the client data shapes consistent.

In simpler terms: React updates the screen when state changes.

## 44. Why SQLite?
SQLite stores the local database in a file and needs little setup. SQLAlchemy provides a mapping between Python objects and tables. A multi-user deployment would need a more deliberate database and migration strategy.

In simpler terms: SQLite is convenient for a local prototype.

## 45. What are REST APIs?
An HTTP API exposes resources through paths and methods. PlayLab uses GET for lists and POST for actions such as generation and approval. The OpenAPI page lists the request shapes.

In simpler terms: The frontend sends requests to backend routes.

## 46. How does the frontend communicate?
api.ts sends fetch requests to the versioned API path. Vite proxies local requests to the backend. Errors are surfaced in the interface when a request fails.

In simpler terms: The browser asks the API for data and actions.

## 47. What is Pydantic?
Pydantic defines typed data models with constraints. Brief limits duration and names allowed formats, while Content describes game fields. Parsing rejects values that do not match those definitions.

In simpler terms: It checks that incoming data has the expected shape.

## 48. How are API failures handled?
The API returns HTTP status codes for missing records, invalid transitions and provider failures. The frontend reads error details and displays a message. The live generation service limits its structured parsing attempts.

In simpler terms: Failures become messages that the interface can show.

<!-- page -->

# Testing and operation

## 49. How is the system tested?
Pytest covers generation, validation and lifecycle routes using an isolated SQLite database and demo provider. Frontend tests check API helper conventions and formatting. A TypeScript and Vite build checks compilation.

In simpler terms: Tests exercise the core flow and build the interface.

## 50. How are versions stored?
Each revision is a new games row with a family ID, version and parent ID. Content and evaluation are stored as JSON snapshots. Editing or iterating leaves the previous content available.

In simpler terms: A revision creates a new record.

## 51. Where is configuration stored?
The backend reads environment variables and a local .env file. The example file selects demo mode. Provider and model settings take effect when the API process starts.

In simpler terms: Local configuration determines which provider runs.

## 52. What happens if structured output fails?
The live provider tries parsing at most twice and logs the exception type. If both attempts fail, the API returns a provider error. No successful game is saved for that attempt.

In simpler terms: A malformed response stops generation after limited attempts.

## 53. What was the hardest engineering problem?
A useful answer can discuss aligning model output with playable structures and review decisions. Point to the schema, validation and publication transitions. Describe the work you personally did and any assistance accurately.

In simpler terms: Explain one concrete challenge and how you handled it.

## 54. What did the first version get wrong?
V1 is a minimal instruction template that omits detailed constraints. The demo benchmark cannot demonstrate a real model failure because it uses curated content. Use a live run or a clearly labeled constructed example when discussing failure.

In simpler terms: Do not claim a measured failure without evidence.

<!-- page -->

# Critical thinking and ownership

## 55. What would you improve in a month?
Prioritize independently checked factual references, richer automated evaluation and repeated benchmark runs. Add player-level experiment assignment and better event completion handling. Choose changes based on the observed limitations.

In simpler terms: Improve evidence quality and measurement first.

## 56. What if a model gives a wrong answer?
A wrong factual answer can pass the schema checks. The reviewer should verify it, reject or edit the draft and review the new version. A report from a player can also prompt investigation.

In simpler terms: A valid structure can still contain a false fact.

## 57. How would you scale to 100,000 players?
Measure traffic and latency before choosing infrastructure. Separate long-running generation from interactive requests, use a shared database and add observability. This prototype has not been load tested at that scale.

In simpler terms: Measure bottlenecks and move heavy work away from player requests.

## 58. What is the biggest evaluation limitation?
The model judge is subjective and can miss factual errors. Demo scores are absent, and the fixed benchmark is small. Independent human labels and repeated runs would strengthen evidence.

In simpler terms: The current scores cannot establish truth.

## 59. What was your individual contribution?
Describe the decisions and code you can explain from direct work. If an AI assistant helped generate the prototype, disclose that assistance and explain your own review, testing and changes. Avoid claiming work you have not performed.

In simpler terms: Be precise about what you did and what tools helped.

## 60. How is this relevant to a content engine role?
The project demonstrates a generation-to-review workflow, structured evaluation and a reproducible comparison. It also connects player behaviour to revision decisions. Explain the local prototype's limits and use only measured results.

In simpler terms: It shows how content quality can be measured and improved.