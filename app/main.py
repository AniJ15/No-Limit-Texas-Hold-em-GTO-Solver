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
        villain_range = request.villain_range or "22+, A2s+, K2s+, Q5s+, J7s+, T7s+, A2o+, K7o+, Q9o+, J9o+"
        result = estimate_equity(hero, board, villain_range, request.rollouts, request.seed)
        result["villain_range_assumption"] = {
            "range": villain_range,
            "source": "user" if request.villain_range else "default",
            "confidence": "high" if request.villain_range else "low",
            "rationale": "Equity endpoint used the supplied range." if request.villain_range else "Equity endpoint used a broad default heads-up range.",
        }
        return result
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
