# My project talk track

## Why I chose it

I wanted to connect my business analytics and data science studies with a practical AI application. A game feed makes the quality problem easy to demonstrate because a player can immediately encounter an unclear question.

## What I built

PlayLab is a local content workflow with a FastAPI backend and React frontend. I can show the brief, draft, validation result, review decision and published player experience. SQLAlchemy stores snapshots and events in SQLite.

Be precise about your own contribution. This project was created with AI coding assistance. Review the code, run the commands and make a change yourself before describing your personal work.

## What failed and how I measured it

The demo benchmark repeated content across cases. The included report gives the observed duplicate count for each version. This reflects a small curated bank. It does not establish how a live model would perform.

For a controlled demonstration, edit a draft so two options are identical. The deterministic validator should flag the duplicate. Create a revised version, inspect validation and explain the publication gate.

## What improved

V2 adds explicit instructions for clarity, unique choices, explanations and audience alignment. The benchmark is ready to compare it with V1 using a live provider. The demo run cannot establish a model improvement.

## What I would build next

I would collect independently checked labels and run repeated paired trials. I would then add randomized player assignment and measure completion with sufficient observations.

## Short explanations

**30 seconds** PlayLab turns game briefs into structured drafts, checks them and routes them through human review. Players can play approved games and leave feedback. I built the local workflow with AI assistance and can show the benchmark and its limits.

**60 seconds** The backend stores each version and its evaluation. The React studio lets a reviewer inspect a draft before publication. The player feed records starts, answers and ratings. I can compare two prompt templates using the same 24 briefs. The included run uses curated demo content, so a live model comparison remains to be done.

**Two minutes** Walk through a brief, a draft and its checks. Explain why a valid answer index can still refer to a false fact. Show approval and publication, play a question, then inspect the analytics. Close with the benchmark's duplicate rate and explain why it reflects the demo bank. Discuss the next step of collecting live repeated runs.

**Technical deep dive** Content is parsed into Pydantic models. The validator checks counts, options and letter multisets. SQLAlchemy persists snapshots and event records. The provider interface separates demo content from live generation and judgment. The benchmark pairs inputs and exports observations.

**Founder explanation** The product helps a small team review a stream of game ideas and learn from player feedback. The prototype demonstrates the workflow locally. It has no measured commercial impact.

**Demo walkthrough** Open the generator, create a draft, inspect its validation, make a duplicate option, save a revision, correct it, approve and publish it. Play the game and submit a rating. Open analytics and explain the denominators.

**Limitations** The demo bank is small, the model judge is subjective and the current app does not randomly assign players to variants. A live benchmark has not been run unless a report explicitly says so.
