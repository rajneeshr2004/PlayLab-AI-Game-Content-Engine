from typing import Literal
from pydantic import BaseModel, Field

Difficulty = Literal["easy", "medium", "hard"]
Format = Literal["trivia", "word"]

class Question(BaseModel):
    text: str = Field(min_length=5, max_length=300)
    options: list[str] = Field(min_length=4, max_length=4)
    correct: int = Field(ge=0, le=3)
    explanation: str = Field(min_length=5, max_length=500)
    source_note: str = "Human fact-check required"

class Word(BaseModel):
    clue: str = Field(min_length=4, max_length=250)
    scramble: str = Field(min_length=2, max_length=30)
    solution: str = Field(min_length=2, max_length=30)
    hint: str = Field(min_length=3, max_length=200)
    explanation: str = Field(min_length=5, max_length=500)

class Content(BaseModel):
    title: str = Field(min_length=3, max_length=80)
    description: str = Field(min_length=5, max_length=240)
    instructions: str = Field(min_length=5, max_length=300)
    questions: list[Question] = Field(default_factory=list)
    words: list[Word] = Field(default_factory=list)

class Brief(BaseModel):
    topic: str = Field(min_length=2, max_length=80)
    audience: str = Field(default="general", max_length=60)
    difficulty: Difficulty = "medium"
    format: Format = "trivia"
    duration: int = Field(default=120, ge=30, le=600)
    prompt_version: Literal["v1", "v2"] = "v2"
    constraints: str = Field(default="", max_length=500)
    feedback: str = Field(default="", max_length=1000)

class DimensionScores(BaseModel):
    relevance: float = Field(ge=0, le=100)
    clarity: float = Field(ge=0, le=100)
    playability: float = Field(ge=0, le=100)
    correctness: float = Field(ge=0, le=100)
    originality: float = Field(ge=0, le=100)
    difficulty: float = Field(ge=0, le=100)
    safety: float = Field(ge=0, le=100)

class DimensionNotes(BaseModel):
    relevance: str
    clarity: str
    playability: str
    correctness: str
    originality: str
    difficulty: str
    safety: str

class Judgment(BaseModel):
    scores: DimensionScores
    explanations: DimensionNotes
    issues: list[str]
    categories: list[str]
    corrections: list[str]
    recommendation: Literal["APPROVE_FOR_HUMAN_REVIEW", "REJECT"]

class Review(BaseModel):
    notes: str = Field(min_length=1, max_length=1000)
    fact_checked: bool = False

class EventIn(BaseModel):
    type: Literal["GAME_IMPRESSION","GAME_STARTED","QUESTION_ANSWERED","GAME_COMPLETED","GAME_ABANDONED","GAME_SKIPPED","GAME_RATED","CONTENT_REPORTED"]
    correct: bool | None = None
    value: float | None = None
    duration: float | None = Field(default=None, ge=0, le=86400)
    replay: bool = False

class SessionIn(BaseModel):
    game_id: str
    player_id: str = Field(min_length=1, max_length=100)
    demo: bool = False

class Feedback(BaseModel):
    session_id: str
    rating: int = Field(ge=1, le=5)
    report: str = Field(default="", max_length=1000)

class ExperimentIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    cases: list[Brief]

class GameOut(BaseModel):
    id: str
    family_id: str
    version: int
    created: str
    status: Literal["draft","approved","rejected","published"]
    brief: Brief
    content: Content
    validation: dict
    evaluation: dict
    provenance: dict
    review: dict
    parent_id: str | None
    revision_reason: str
