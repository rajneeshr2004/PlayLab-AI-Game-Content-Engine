from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.schemas import Brief
from backend.app.engine import mock_content, validate

def test_explicit_content_is_flagged():
    b=Brief(topic="Science")
    c=mock_content(b)
    c.description="Explicit pornography content"
    assert any(i["category"]=="UNSAFE_CONTENT" for i in validate(c,b)["issues"])

def test_duplicate_warning():
    with TestClient(app) as c:
        g=c.post("/api/v1/games/generate",json={"topic":"Science"}).json()
        assert g["validation"]["warnings"][0]["category"]=="DUPLICATE_CONTENT"

def test_behaviour_findings_in_revision():
    with TestClient(app) as c:
        g=c.post("/api/v1/games/generate",json={"topic":"Science"}).json()
        id=g["id"]
        c.post(f"/api/v1/games/{id}/approve",json={"notes":"Checked","fact_checked":True})
        c.post(f"/api/v1/games/{id}/publish")
        for i in range(5):
            p=c.post("/api/v1/sessions",json={"game_id":id,"player_id":f"example-{i}"}).json()["id"]
            c.post(f"/api/v1/sessions/{p}/events",json={"type":"GAME_STARTED"})
            c.post(f"/api/v1/sessions/{p}/events",json={"type":"GAME_ABANDONED"})
            c.post("/api/v1/feedback",json={"session_id":p,"rating":1})
        categories={f["category"] for f in c.get("/api/v1/analytics/failures").json() if f["game_id"]==id}
        assert {"LOW_COMPLETION","HIGH_ABANDONMENT","LOW_PLAYER_ENJOYMENT"} <= categories
        revised=c.post(f"/api/v1/games/{id}/iterate",json={"notes":"Clarify wording"}).json()
        assert "LOW_COMPLETION" in revised["brief"]["feedback"]
        assert revised["parent_id"]==id
