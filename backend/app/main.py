import os
from collections import Counter
from contextlib import asynccontextmanager
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from .db import *
from .schemas import *
from . import engine as eng
from .prompts import PROMPTS

def db():
    with Session() as s: yield s

def find(s, model, id):
    obj=s.get(model,id)
    if not obj: raise HTTPException(404,"Record not found")
    return obj

def game_dict(g):
    return {k:getattr(g,k) for k in ["id","family_id","version","created","status","brief","content","validation","evaluation","provenance","review","parent_id","revision_reason"]}

def public_game(g):
    d=game_dict(g)
    d={k:d[k] for k in ["id","family_id","version","brief","content","created"]}
    d["content"]={**d["content"],"questions":[{"text":q["text"],"options":q["options"]} for q in d["content"]["questions"]],"words":[{"clue":w["clue"],"scramble":w["scramble"],"hint":w["hint"]} for w in d["content"]["words"]]}
    return d

def duplicate_warnings(s,g):
    def items(content):
        rows=content.get("questions",[]) or content.get("words",[])
        return {" ".join((r.get("text") or r.get("solution","")).lower().split()) for r in rows}
    current=items(g.content)
    warnings=[]
    for other in s.scalars(select(Game).where(Game.family_id!=g.family_id)):
        previous=items(other.content)
        similarity=len(current & previous)/len(current | previous) if current | previous else 0
        if similarity>=0.8:
            warnings.append({"category":"DUPLICATE_CONTENT","message":f"Similar to game {other.id} (item overlap {similarity:.0%})."})
            break
    g.validation={**g.validation,"warnings":warnings}

def save_failures(s,g):
    for issue in g.validation.get("issues",[]):
        s.add(Failure(game_id=g.id,version=g.version,prompt_version=g.brief["prompt_version"],category=issue["category"],severity="hard",explanation=issue["message"],method="deterministic",remediation="Edit the content and validate a new version."))
    for warning in g.validation.get("warnings",[]):
        s.add(Failure(game_id=g.id,version=g.version,prompt_version=g.brief["prompt_version"],category=warning["category"],severity="advisory",explanation=warning["message"],method="item overlap",remediation="Review the related game and consider new content."))
    for category in g.evaluation.get("categories",[]):
        if category in eng.CATEGORIES:
            s.add(Failure(game_id=g.id,version=g.version,prompt_version=g.brief["prompt_version"],category=category,severity="advisory",explanation="Judge flagged this category.",method="judge",remediation="Inspect judge corrections and review the content."))

def create_game(s,b,parent=None):
    try: content,validation,evaluation,meta=eng.generate(b)
    except Exception as exc:
        s.add(Failure(game_id=None,version=1,prompt_version=b.prompt_version,category="INVALID_JSON" if isinstance(exc,ValueError) else "INVALID_SCHEMA",severity="hard",explanation="Provider operation failed: "+type(exc).__name__,method="provider",remediation="Inspect provider availability and the requested output shape.")); s.commit()
        raise HTTPException(502,"Generation or evaluation failed. Check provider configuration and retry.") from exc
    g=Game(brief=b.model_dump(),content=content,validation=validation,evaluation=evaluation,provenance=meta,
           family_id=parent.family_id if parent else uid(),version=(parent.version+1 if parent else 1),
           parent_id=parent.id if parent else None,revision_reason=b.feedback if parent else "")
    s.add(g); s.flush(); duplicate_warnings(s,g); save_failures(s,g); s.commit()
    return game_dict(g)

def seed():
    init()
    with Session() as s:
        if s.scalar(select(Game.id).limit(1)): return
        for topic,fmt in [("Science","trivia"),("Technology","trivia"),("Nature","trivia"),("Language","trivia"),("Logic","trivia"),("History","trivia"),("General knowledge","trivia"),("Nature","word")]:
            b=Brief(topic=topic,format=fmt,difficulty="easy")
            c=eng.mock_content(b)
            s.add(Game(brief=b.model_dump(),content=c.model_dump(),validation=eng.validate(c,b),
                evaluation=eng.DemoProvider().judge(c,b),provenance={"provider":"curated seed","prompt_version":"v2"},
                status="published",review={"notes":"Curated example seed, reviewed in source.","fact_checked":True}))
        s.commit()

@asynccontextmanager
async def lifespan(app):
    seed()
    yield

app=FastAPI(title="PlayLab API",version="1.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],allow_methods=["*"],allow_headers=["*"])
prefix="/api/v1"

@app.get("/health")
def health(): return {"status":"ok"}

@app.get(prefix+"/status")
def status(): return {"provider":"openai" if isinstance(eng.provider(),eng.OpenAIProvider) else "demo","formats":["trivia","word"],"version":"1.0"}

@app.post(prefix+"/games/generate",status_code=201,response_model=GameOut)
def generate(b:Brief,s=Depends(db)): return create_game(s,b)

@app.get(prefix+"/games",response_model=list[GameOut])
def games(offset:int=Query(0,ge=0),limit:int=Query(100,ge=1,le=200),s=Depends(db)):
    return [game_dict(g) for g in s.scalars(select(Game).order_by(Game.created.desc()).offset(offset).limit(limit))]

@app.get(prefix+"/games/{game_id}",response_model=GameOut)
def game(game_id:str,s=Depends(db)): return game_dict(find(s,Game,game_id))

@app.post(prefix+"/games/{game_id}/evaluate")
def evaluate(game_id:str,s=Depends(db)):
    g=find(s,Game,game_id); b=Brief.model_validate(g.brief); c=Content.model_validate(g.content)
    g.validation=eng.validate(c,b)
    try: g.evaluation=eng.provider().judge(c,b)
    except Exception as exc: raise HTTPException(502,"Evaluation failed") from exc
    g.status="draft"; g.review={}
    save_failures(s,g); s.commit(); return game_dict(g)

@app.post(prefix+"/games/{game_id}/approve")
def approve(game_id:str,r:Review,s=Depends(db)):
    g=find(s,Game,game_id)
    if not g.validation.get("passed"): raise HTTPException(409,"Hard validation must pass")
    if not r.fact_checked: raise HTTPException(409,"Confirm human fact-checking before approval")
    if g.status!="draft": raise HTTPException(409,"Only drafts can be approved")
    g.status="approved"; g.review=r.model_dump(); s.commit(); return game_dict(g)

@app.post(prefix+"/games/{game_id}/publish")
def publish(game_id:str,s=Depends(db)):
    g=find(s,Game,game_id)
    if g.status!="approved" or not g.validation.get("passed"): raise HTTPException(409,"Human approval required")
    g.status="published"; s.commit(); return game_dict(g)

@app.post(prefix+"/games/{game_id}/reject")
def reject(game_id:str,r:Review,s=Depends(db)):
    g=find(s,Game,game_id); g.status="rejected"; g.review=r.model_dump(); s.commit(); return game_dict(g)

class Edit(BaseModel):
    content: Content
    reason: str = Field(min_length=3,max_length=1000)

@app.post(prefix+"/games/{game_id}/edit",status_code=201)
def edit(game_id:str,e:Edit,s=Depends(db)):
    old=find(s,Game,game_id); b=Brief.model_validate(old.brief)
    version=s.scalar(select(Game.version).where(Game.family_id==old.family_id).order_by(Game.version.desc()).limit(1))+1
    g=Game(family_id=old.family_id,version=version,parent_id=old.id,revision_reason=e.reason,brief=old.brief,
        content=e.content.model_dump(),validation=eng.validate(e.content,b),evaluation=eng.DemoProvider().judge(e.content,b),
        provenance={"provider":"human edit","parent":old.id})
    s.add(g); s.flush(); save_failures(s,g); s.commit(); return game_dict(g)

def behavior_findings(s,g):
    sessions=list(s.scalars(select(PlaySession).where(PlaySession.game_id==g.id,PlaySession.demo==False)))
    ids={p.id for p in sessions}
    events=[e for e in s.scalars(select(Event)) if e.session_id in ids]
    started={e.session_id for e in events if e.payload.get("type")=="GAME_STARTED"}
    abandoned={e.session_id for e in events if e.payload.get("type")=="GAME_ABANDONED"} & started
    completed={p.id for p in sessions if p.completed} & started
    ratings=[r.rating for r in s.scalars(select(Rating)) if r.session_id in ids]
    findings=[]
    if len(started)>=5:
        if len(completed)/len(started)<0.5:
            findings.append(("LOW_COMPLETION",f"{len(completed)} of {len(started)} starts completed."))
        if len(abandoned)/len(started)>0.4:
            findings.append(("HIGH_ABANDONMENT",f"{len(abandoned)} of {len(started)} starts were abandoned."))
    if len(ratings)>=5 and sum(ratings)/len(ratings)<3:
        findings.append(("LOW_PLAYER_ENJOYMENT",f"Mean rating {sum(ratings)/len(ratings):.1f} from {len(ratings)} ratings."))
    return findings

@app.post(prefix+"/games/{game_id}/iterate",status_code=201)
def iterate(game_id:str,r:Review,s=Depends(db)):
    old=find(s,Game,game_id)
    findings=behavior_findings(s,old)
    issues=[i["message"] for i in old.validation.get("issues",[])]
    issues += [f"{k}: {v:.0f}/100" for k,v in old.evaluation.get("scores",{}).items() if v<60]
    issues += [f"{k}: {v}" for k,v in findings]
    feedback=(r.notes+"\nObserved findings: "+"; ".join(issues or ["No threshold findings."]))[:1000]
    b=Brief.model_validate({**old.brief,"feedback":feedback})
    return create_game(s,b,old)

@app.get(prefix+"/feed")
def feed(interests:str="",difficulty:str="",player_id:str="",s=Depends(db)):
    prefs={x.strip().lower() for x in interests.split(",") if x.strip()}
    gs=list(s.scalars(select(Game).where(Game.status=="published").order_by(Game.created.desc())))
    import random
    sessions=list(s.scalars(select(PlaySession).where(PlaySession.demo==False)))
    by_id={p.id:p for p in sessions}
    own=[p for p in sessions if player_id and p.player_id==player_id]
    seen={p.game_id for p in own if p.completed}
    own_ids={p.id for p in own}
    skips=set()
    for e in s.scalars(select(Event)):
        if e.session_id in own_ids and e.payload.get("type")=="GAME_SKIPPED":
            skips.add(by_id[e.session_id].game_id)
    ratings={}
    for r in s.scalars(select(Rating)):
        if r.session_id in own_ids:
            ratings.setdefault(by_id[r.session_id].game_id,[]).append(r.rating)
    starts=Counter(p.game_id for p in sessions)
    finishes=Counter(p.game_id for p in sessions if p.completed)
    def rank(pair):
        i,g=pair
        score=g.evaluation.get("score")
        quality=(score if score is not None else 50)/100
        completion=(finishes[g.id]+1)/(starts[g.id]+2)
        rating=(sum(ratings[g.id])/len(ratings[g.id])-3)/2 if g.id in ratings else 0
        exploration=random.Random((player_id or "guest")+g.id).random()*0.1
        return (3*(g.brief["topic"].lower() in prefs)+2*(g.brief["difficulty"]==difficulty)
                +quality+0.3*completion+0.4*rating-2*(g.id in seen)-0.5*(g.id in skips)
                +0.2/(i+2)+exploration)
    return [public_game(g) for _,g in sorted(enumerate(gs),key=rank,reverse=True)]

@app.post(prefix+"/sessions",status_code=201)
def start_session(data:SessionIn,s=Depends(db)):
    g=find(s,Game,data.game_id)
    if g.status!="published": raise HTTPException(409,"Game is not published")
    p=PlaySession(**data.model_dump()); s.add(p); s.flush(); s.commit(); return {"id":p.id}

@app.post(prefix+"/sessions/{session_id}/events",status_code=201)
def event(session_id:str,e:EventIn,s=Depends(db)):
    find(s,PlaySession,session_id)
    s.add(Event(session_id=session_id,payload=e.model_dump())); s.commit(); return {"ok":True}

class Answer(BaseModel):
    index:int=Field(ge=0)
    answer:str=Field(max_length=100)

@app.post(prefix+"/sessions/{session_id}/answer")
def answer(session_id:str,a:Answer,s=Depends(db)):
    p=find(s,PlaySession,session_id); g=find(s,Game,p.game_id)
    if p.completed: raise HTTPException(409,"Session already completed")
    items=g.content["questions"] if g.brief["format"]=="trivia" else g.content["words"]
    if a.index>=len(items): raise HTTPException(422,"Invalid item index")
    q=items[a.index]
    correct=a.answer==str(q["correct"]) if g.brief["format"]=="trivia" else a.answer.strip().upper()==q["solution"].upper()
    s.add(Event(session_id=p.id,payload={"type":"QUESTION_ANSWERED","correct":correct,"index":a.index}))
    s.commit()
    return {"correct":correct,"explanation":q["explanation"],"answer":q["options"][q["correct"]] if "options" in q else q["solution"]}

class Finish(BaseModel):
    duration:float=Field(ge=0,le=86400)
    replay:bool=False

@app.post(prefix+"/sessions/{session_id}/complete")
def complete(session_id:str,f:Finish,s=Depends(db)):
    p=find(s,PlaySession,session_id)
    if p.completed: raise HTTPException(409,"Already completed")
    p.completed=True; s.add(Event(session_id=p.id,payload={"type":"GAME_COMPLETED",**f.model_dump()})); s.commit()
    return {"ok":True}

@app.post(prefix+"/feedback",status_code=201)
def feedback(f:Feedback,s=Depends(db)):
    p=find(s,PlaySession,f.session_id)
    if s.scalar(select(Rating.id).where(Rating.session_id==p.id)): raise HTTPException(409,"Feedback already recorded")
    s.add(Rating(session_id=p.id,rating=f.rating,report=f.report))
    s.add(Event(session_id=p.id,payload={"type":"GAME_RATED","value":f.rating}))
    if f.report: s.add(Event(session_id=p.id,payload={"type":"CONTENT_REPORTED"}))
    s.commit(); return {"ok":True}

def metrics(s,demo=False):
    sessions=list(s.scalars(select(PlaySession).where(PlaySession.demo==demo)))
    ids={p.id for p in sessions}
    events=[e.payload for e in s.scalars(select(Event)) if e.session_id in ids]
    ratings=[r.rating for r in s.scalars(select(Rating)) if r.session_id in ids]
    counts=Counter(e.get("type") for e in events)
    answered=[e for e in events if e.get("type")=="QUESTION_ANSWERED"]
    completed=[e for e in events if e.get("type")=="GAME_COMPLETED"]
    ratio=lambda a,b: round(100*a/b,2) if b else None
    return {"demo":demo,"sessions":len(sessions),"counts":dict(counts),
        "completion_rate":ratio(counts["GAME_COMPLETED"],counts["GAME_STARTED"]),
        "start_rate":ratio(counts["GAME_STARTED"],counts["GAME_IMPRESSION"]),
        "skip_rate":ratio(counts["GAME_SKIPPED"],counts["GAME_IMPRESSION"]),
        "accuracy":ratio(sum(e.get("correct") is True for e in answered),len(answered)),
        "average_duration":round(sum(e.get("duration",0) for e in completed)/len(completed),2) if completed else None,
        "satisfaction":round(sum(ratings)/len(ratings),2) if ratings else None,
        "replay_rate":ratio(sum(bool(e.get("replay")) for e in completed),len(completed)),
        "abandonment_rate":ratio(counts["GAME_ABANDONED"],counts["GAME_STARTED"])}

@app.get(prefix+"/analytics/overview")
def overview(demo:bool=False,s=Depends(db)): return metrics(s,demo)

@app.get(prefix+"/analytics/failures")
def failures(s=Depends(db)):
    for g in s.scalars(select(Game)):
        for category,explanation in behavior_findings(s,g):
            exists=s.scalar(select(Failure.id).where(Failure.game_id==g.id,Failure.category==category,Failure.method=="player events").limit(1))
            if not exists:
                s.add(Failure(game_id=g.id,version=g.version,prompt_version=g.brief["prompt_version"],category=category,severity="advisory",explanation=explanation,method="player events",remediation="Review feedback and consider a new version."))
    s.commit()
    return [{k:getattr(f,k) for k in ["id","game_id","version","prompt_version","category","severity","explanation","method","remediation","created"]} for f in s.scalars(select(Failure).order_by(Failure.created.desc()))]

@app.get(prefix+"/prompts")
def prompts(): return PROMPTS

@app.get(prefix+"/prompts/{version}")
def prompt(version:str):
    if version not in PROMPTS: raise HTTPException(404,"Unknown prompt")
    return {"version":version,"text":PROMPTS[version]}

@app.get(prefix+"/experiments")
def experiments(s=Depends(db)):
    return [{"id":e.id,"name":e.name,"results":e.results,"created":e.created} for e in s.scalars(select(Experiment))]

@app.post(prefix+"/experiments",status_code=201)
def experiment(data:ExperimentIn,s=Depends(db)):
    if not 1<=len(data.cases)<=20: raise HTTPException(422,"Use 1–20 cases")
    results=[]
    for case in data.cases:
        for v in ("v1","v2"):
            b=case.model_copy(update={"prompt_version":v})
            try:
                c,val,ev,meta=eng.generate(b)
                results.append({"topic":b.topic,"version":v,"validation":val,"evaluation":ev,"provenance":meta})
            except Exception:
                results.append({"topic":b.topic,"version":v,"error":"Generation failed"})
    e=Experiment(name=data.name,results=results); s.add(e); s.commit()
    return {"id":e.id,"name":e.name,"results":results}
