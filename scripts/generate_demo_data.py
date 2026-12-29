"""Create explicitly marked synthetic sessions for dashboard demonstration."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.app.main import seed
from backend.app.db import *
from sqlalchemy import select
seed()
with Session() as s:
    games=list(s.scalars(select(Game).where(Game.status=="published")))
    for i in range(12):
        p=PlaySession(game_id=games[i%len(games)].id,player_id=f"demo-{i}",demo=True,completed=i%4!=0)
        s.add(p);s.flush()
        for kind in ["GAME_IMPRESSION","GAME_STARTED"]:
            s.add(Event(session_id=p.id,payload={"type":kind}))
        if p.completed:
            s.add(Event(session_id=p.id,payload={"type":"QUESTION_ANSWERED","correct":i%3!=0}))
            s.add(Event(session_id=p.id,payload={"type":"GAME_COMPLETED","duration":30+i,"replay":i%3==0}))
            s.add(Rating(session_id=p.id,rating=3+i%3,report=""))
        else: s.add(Event(session_id=p.id,payload={"type":"GAME_ABANDONED"}))
    s.commit()
print("Added 12 synthetic sessions marked demo=True.")
