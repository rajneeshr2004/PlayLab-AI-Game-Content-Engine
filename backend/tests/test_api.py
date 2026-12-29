from fastapi.testclient import TestClient
from backend.app.main import app

def test_lifecycle():
    with TestClient(app) as c:
        assert c.get("/health").json()["status"]=="ok"
        g=c.post("/api/v1/games/generate",json={"topic":"Science"}).json()
        assert g["status"]=="draft"
        gid=g["id"]
        assert c.post(f"/api/v1/games/{gid}/publish").status_code==409
        assert c.post(f"/api/v1/games/{gid}/approve",json={"notes":"Checked","fact_checked":False}).status_code==409
        assert c.post(f"/api/v1/games/{gid}/approve",json={"notes":"Checked","fact_checked":True}).status_code==200
        assert c.post(f"/api/v1/games/{gid}/publish").json()["status"]=="published"
        p=c.post("/api/v1/sessions",json={"game_id":gid,"player_id":"test"}).json()["id"]
        c.post(f"/api/v1/sessions/{p}/events",json={"type":"GAME_IMPRESSION"})
        c.post(f"/api/v1/sessions/{p}/events",json={"type":"GAME_STARTED"})
        a=c.post(f"/api/v1/sessions/{p}/answer",json={"index":0,"answer":"0"}).json()
        assert a["correct"]
        assert c.post(f"/api/v1/sessions/{p}/complete",json={"duration":20}).status_code==200
        assert c.post("/api/v1/feedback",json={"session_id":p,"rating":4}).status_code==201
        m=c.get("/api/v1/analytics/overview").json()
        assert m["completion_rate"]==100 and m["accuracy"]==100 and m["satisfaction"]==4
        rev=c.post(f"/api/v1/games/{gid}/iterate",json={"notes":"Make instructions clearer"}).json()
        assert rev["parent_id"]==gid and rev["version"]==2 and rev["status"]=="draft"
        assert c.post(f"/api/v1/games/{rev['id']}/reject",json={"notes":"Needs work"}).json()["status"]=="rejected"

def test_word_flow():
    with TestClient(app) as c:
        g=c.post("/api/v1/games/generate",json={"topic":"Nature","format":"word"}).json()
        c.post(f"/api/v1/games/{g['id']}/approve",json={"notes":"Checked","fact_checked":True})
        c.post(f"/api/v1/games/{g['id']}/publish")
        p=c.post("/api/v1/sessions",json={"game_id":g["id"],"player_id":"word-test","demo":True}).json()["id"]
        assert c.post(f"/api/v1/sessions/{p}/answer",json={"index":0,"answer":"MICROSCOPE"}).json()["correct"]
        assert c.get("/api/v1/analytics/overview?demo=true").json()["sessions"]>=1
        assert c.post(f"/api/v1/games/{g['id']}/evaluate").status_code==200
