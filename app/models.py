from __future__ import annotations

from pydantic import BaseModel, Field


class EquityRequest(BaseModel):
    hero_hand: list[str] = Field(default_factory=list)
    board: list[str] = Field(default_factory=list)
    villain_range: str | None = None
    rollouts: int = Field(2000, ge=100, le=50000)
    seed: int = 7


class Scenario(BaseModel):
    hero_position: str = "Button"
    hero_hand: list[str]
    board: list[str] = Field(default_factory=list)
    villain_range: str | None = None
    small_blind_bb: float = Field(0.5, gt=0)
    big_blind_bb: float = Field(1, gt=0)
    effective_stack_bb: float = Field(100, gt=0)
    pot_bb: float = Field(6.5, gt=0)
    street: str = "flop"
    action_history: list[str] = Field(default_factory=list)
    available_actions: list[str] = Field(default_factory=lambda: ["check", "bet 33% pot", "bet 75% pot", "all-in"])
    cfr_iterations: int = Field(1000, ge=10, le=100000)
    rollouts: int = Field(5000, ge=100, le=50000)
    seed: int = 7


class EVRequest(BaseModel):
    scenario: Scenario
    candidate_actions: list[str] | None = None
