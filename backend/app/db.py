import os, uuid
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import create_engine, String, Integer, Boolean, Float, JSON, ForeignKey, Text
from sqlalchemy.orm import DeclarativeBase, mapped_column, sessionmaker

def uid(): return str(uuid.uuid4())
def now(): return datetime.now(timezone.utc).isoformat()

default_db = "sqlite:///" + str(Path(__file__).resolve().parents[2] / "playlab.db").replace("\\", "/")
url = os.getenv("DATABASE_URL") or default_db
engine = create_engine(url, connect_args={"check_same_thread": False} if url.startswith("sqlite") else {})
Session = sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase): pass
class Game(Base):
    __tablename__ = "games"
    id = mapped_column(String, primary_key=True, default=uid)
    family_id = mapped_column(String, index=True, default=uid)
    version = mapped_column(Integer, default=1)
    created = mapped_column(String, default=now)
    status = mapped_column(String, default="draft", index=True)
    brief = mapped_column(JSON)
    content = mapped_column(JSON)
    validation = mapped_column(JSON)
    evaluation = mapped_column(JSON)
    provenance = mapped_column(JSON)
    review = mapped_column(JSON, default=dict)
    parent_id = mapped_column(String, nullable=True)
    revision_reason = mapped_column(Text, default="")

class Failure(Base):
    __tablename__ = "failures"
    id = mapped_column(String, primary_key=True, default=uid)
    game_id = mapped_column(String, ForeignKey("games.id"), index=True)
    version = mapped_column(Integer)
    prompt_version = mapped_column(String)
    category = mapped_column(String)
    severity = mapped_column(String)
    explanation = mapped_column(Text)
    method = mapped_column(String)
    remediation = mapped_column(Text)
    created = mapped_column(String, default=now)

class PlaySession(Base):
    __tablename__ = "sessions"
    id = mapped_column(String, primary_key=True, default=uid)
    game_id = mapped_column(String, ForeignKey("games.id"), index=True)
    player_id = mapped_column(String, index=True)
    demo = mapped_column(Boolean, default=False)
    created = mapped_column(String, default=now)
    completed = mapped_column(Boolean, default=False)

class Event(Base):
    __tablename__ = "events"
    id = mapped_column(String, primary_key=True, default=uid)
    session_id = mapped_column(String, ForeignKey("sessions.id"), index=True)
    payload = mapped_column(JSON)
    created = mapped_column(String, default=now)

class Rating(Base):
    __tablename__ = "ratings"
    id = mapped_column(String, primary_key=True, default=uid)
    session_id = mapped_column(String, ForeignKey("sessions.id"), unique=True)
    rating = mapped_column(Integer)
    report = mapped_column(Text)
    created = mapped_column(String, default=now)

class Experiment(Base):
    __tablename__ = "experiments"
    id = mapped_column(String, primary_key=True, default=uid)
    name = mapped_column(String)
    results = mapped_column(JSON)
    created = mapped_column(String, default=now)

def init(): Base.metadata.create_all(engine)
