from fastapi import FastAPI, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Tuple
import os

from auth import verify_init_data
from store import STORE
from logic import roll_colors, moon_phase

app = FastAPI(title="Men_in_therapy Fortune API")

ALLOWED = [x.strip() for x in os.getenv("ALLOWED_ORIGINS","").split(",") if x.strip()]
if not ALLOWED:
    ALLOWED = ["http://localhost:5173", "http://127.0.0.1:5173"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class StartResp(BaseModel):
    ok: bool
    attempts: int = 0
    pair_index: Optional[int] = None
    cooldown_sec: int = 0
    message: Optional[str] = None

class RollResp(BaseModel):
    ok: bool
    attempts: int
    pair_index: Optional[int]
    colors: Tuple[str, str]
    is_pair: bool
    is_final: bool
    cooldown_sec: int = 0
    moon: Optional[dict] = None
    message: Optional[str] = None

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/session/start", response_model=StartResp)
def start(init_data: Optional[str] = Header(None, alias="X-Telegram-InitiData")):
    user = verify_init_data(init_data or "")
    if not user:
        return StartResp(ok=False, message="initData недействительна", cooldown_sec=0)
    uid = int(user["id"])
    can, remain = STORE.can_play(uid)
    if not can:
        return StartResp(ok=False, attempts=0, pair_index=None, cooldown_sec=remain, message="Кулдаун")
    info = STORE.start_session(uid)
    return StartResp(ok=True, attempts=info["attempt"], pair_index=info["pair_index"], cooldown_sec=0)

@app.post("/session/roll", response_model=RollResp)
def roll(init_data: Optional[str] = Header(None, alias="X-Telegram-InitiData")):
    user = verify_init_data(init_data or "")
    if not user:
        return RollResp(ok=False, attempts=0, pair_index=None, colors=("", ""), is_pair=False, is_final=True, message="initData недействительна")
    uid = int(user["id"])
    can, remain = STORE.can_play(uid)
    if not can:
        return RollResp(ok=False, attempts=0, pair_index=None, colors=("", ""), is_pair=False, is_final=True, cooldown_sec=remain, message="Кулдаун")

    info = STORE.get(uid)
    if info["attempt"] == 0 and info["pair_index"] is None:
        STORE.start_session(uid)
        info = STORE.get(uid)

    if info["attempt"] >= 3:
        return RollResp(ok=False, attempts=3, pair_index=info["pair_index"], colors=("", ""), is_pair=False, is_final=True, cooldown_sec=remain, message="Лимит бросков")

    a, b = roll_colors()
    info["attempt"] += 1
    is_pair = (a == b)
    if is_pair and info["pair_index"] is None:
        info["pair_index"] = info["attempt"]

    is_final = (info["pair_index"] is not None) or (info["attempt"] == 3)
    if is_final:
        STORE.end_session(uid)
        _, new_remain = STORE.can_play(uid)
        return RollResp(ok=True, attempts=info["attempt"], pair_index=info["pair_index"], colors=(a,b), is_pair=is_pair, is_final=True, cooldown_sec=new_remain, moon=moon_phase())
    else:
        STORE.set(uid, info)
        return RollResp(ok=True, attempts=info["attempt"], pair_index=info["pair_index"], colors=(a,b), is_pair=is_pair, is_final=False)