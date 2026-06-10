from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .cards import parse_cards
from .cfr_solver import solve_scenario
from .models import EVRequest, EquityRequest, Scenario
from .monte_carlo import estimate_action_evs, estimate_equity

app = FastAPI(title="Heads-Up No-Limit Texas Hold'em GTO Solver")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "engine": "approximate-cfr-plus-monte-carlo"}


@app.post("/api/equity")
def equity(request: EquityRequest) -> dict:
    try:
        hero = parse_cards(request.hero_hand)
        board = parse_cards(request.board)
        if len(hero) != 2:
            raise ValueError("Hero must have exactly two cards")
        return estimate_equity(hero, board, request.villain_range, request.rollouts, request.seed)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/ev")
def ev(request: EVRequest) -> dict:
    try:
        return estimate_action_evs(request.scenario, request.candidate_actions)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/solve")
def solve(scenario: Scenario) -> dict:
    try:
        return solve_scenario(scenario)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
