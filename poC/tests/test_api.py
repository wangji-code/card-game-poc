
import os
import sys
from fastapi.testclient import TestClient

# Ensure repo root is on sys.path so `poC` package can be imported regardless of cwd
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from poC.server import app


client = TestClient(app)


def test_create_match_and_get_state():
    r = client.post("/api/v1/match", json={})
    assert r.status_code == 200
    data = r.json()
    assert "match_id" in data
    match_id = data["match_id"]

    r2 = client.get(f"/api/v1/match/{match_id}/state")
    assert r2.status_code == 200
    state = r2.json()
    assert state["match"]["match_id"] == match_id


def test_duel_action():
    r = client.post("/api/v1/match", json={})
    match_id = r.json()["match_id"]
    payload = {
        "player_id": "p1",
        "action": "duel",
        "payload": {
            "card_a": {"name": "A", "attack": 3, "hp": 5},
            "card_b": {"name": "B", "attack": 2, "hp": 2},
        },
    }
    r2 = client.post(f"/api/v1/match/{match_id}/action", json=payload)
    assert r2.status_code == 200
    res = r2.json()
    assert res["result"] == "A"


def test_action_errors():
    r = client.post("/api/v1/match", json={})
    match_id = r.json()["match_id"]
    # missing payload
    payload = {"player_id": "p1", "action": "duel"}
    r2 = client.post(f"/api/v1/match/{match_id}/action", json=payload)
    assert r2.status_code == 400
