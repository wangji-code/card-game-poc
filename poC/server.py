from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
from uuid import uuid4
import random
from .game_engine import Card, duel

app = FastAPI()

# In-memory match store for PoC
MATCHES: Dict[str, Dict[str, Any]] = {}


class CreateMatchReq(BaseModel):
    seed: Optional[int] = None


class ActionReq(BaseModel):
    player_id: str
    action: str
    payload: Optional[Dict[str, Any]] = None


@app.post("/api/v1/match")
def create_match(req: CreateMatchReq):
    match_id = str(uuid4())
    seed = req.seed if req.seed is not None else random.randrange(1 << 30)
    rng = random.Random(seed)
    # Simple deterministic decks for PoC
    deck_a = [f"card_{i:03d}" for i in range(1, 21)]
    deck_b = [f"card_{i:03d}" for i in range(21, 41)]
    rng.shuffle(deck_a)
    rng.shuffle(deck_b)
    state = {
        "match_id": match_id,
        "seed": seed,
        "seq": 0,
        "players": {
            "p1": {"hp": 20, "mana": 0, "deck": deck_a, "hand": []},
            "p2": {"hp": 20, "mana": 0, "deck": deck_b, "hand": []},
        },
        "events": [],
    }
    MATCHES[match_id] = state
    return {"match_id": match_id, "seed": seed}


@app.post("/api/v1/match/{match_id}/action")
def post_action(match_id: str, req: ActionReq):
    match = MATCHES.get(match_id)
    if not match:
        raise HTTPException(status_code=404, detail="match not found")
    match["seq"] += 1
    seq = match["seq"]
    if req.action == "duel":
        payload = req.payload or {}
        a = payload.get("card_a")
        b = payload.get("card_b")
        if not a or not b:
            raise HTTPException(status_code=400, detail="missing card payload")
        card_a = Card(a.get("name", "A"), a.get("attack", 0), a.get("hp", 1))
        card_b = Card(b.get("name", "B"), b.get("attack", 0), b.get("hp", 1))
        winner = duel(card_a, card_b)
        event = {"seq": seq, "type": "duel", "player": req.player_id, "result": winner}
        match["events"].append(event)
        return {"seq": seq, "result": winner}
    elif req.action == "noop":
        event = {"seq": seq, "type": "noop", "player": req.player_id}
        match["events"].append(event)
        return {"seq": seq, "result": "ok"}
    else:
        raise HTTPException(status_code=400, detail="unsupported action")


@app.get("/api/v1/match/{match_id}/state")
def get_state(match_id: str):
    match = MATCHES.get(match_id)
    if not match:
        raise HTTPException(status_code=404, detail="match not found")
    return {"match": match}
