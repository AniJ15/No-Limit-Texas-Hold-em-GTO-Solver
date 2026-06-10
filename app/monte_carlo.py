from __future__ import annotations

import math
import random
from statistics import pstdev

from .cards import Card, parse_cards, remaining_deck
from .hand_evaluator import compare
from .range_parser import WeightedCombo, parse_range
from .range_inference import infer_villain_range


def _complete_board(rng: random.Random, hero: list[Card], villain: list[Card], board: list[Card]) -> list[Card]:
    needed = 5 - len(board)
    deck = remaining_deck(hero + villain + board)
    return board + rng.sample(deck, needed)


def estimate_equity(
    hero_cards: list[Card],
    board_cards: list[Card],
    villain_range: str | None,
    rollouts: int,
    seed: int = 7,
) -> dict:
    blocked = hero_cards + board_cards
    combos = parse_range(villain_range or "", blocked)
    if not combos:
        raise ValueError("Villain range has no valid combos after blockers")
    rng = random.Random(seed)
    wins = ties = losses = 0
    returns: list[float] = []
    for _ in range(rollouts):
        villain = list(rng.choice(combos).cards)
        board = _complete_board(rng, hero_cards, villain, board_cards)
        result = compare(hero_cards, villain, board)
        if result > 0:
            wins += 1
            returns.append(1.0)
        elif result == 0:
            ties += 1
            returns.append(0.5)
        else:
            losses += 1
            returns.append(0.0)
    equity = (wins + ties * 0.5) / rollouts
    sd = pstdev(returns) if len(returns) > 1 else 0.0
    margin = 1.96 * sd / math.sqrt(rollouts)
    return {
        "hero_equity": equity,
        "villain_equity": 1 - equity,
        "win_pct": wins / rollouts,
        "tie_pct": ties / rollouts,
        "loss_pct": losses / rollouts,
        "std_dev": sd,
        "confidence_interval": [max(0, equity - margin), min(1, equity + margin)],
        "villain_combos": len(combos),
        "sampled_returns": returns[:250],
    }


def action_cost(action: str, pot_bb: float, stack_bb: float) -> float:
    text = action.lower()
    if "all" in text:
        return stack_bb
    if "75" in text:
        return min(stack_bb, pot_bb * 0.75)
    if "33" in text:
        return min(stack_bb, pot_bb * 0.33)
    if "50" in text or "half" in text:
        return min(stack_bb, pot_bb * 0.5)
    if "call" in text:
        return min(stack_bb, pot_bb * 0.5)
    return 0.0


def estimate_action_evs(scenario, actions: list[str] | None = None) -> dict:
    hero = parse_cards(scenario.hero_hand)
    board = parse_cards(scenario.board)
    inferred_range = infer_villain_range(scenario)
    equity = estimate_equity(hero, board, inferred_range.range_text, scenario.rollouts, scenario.seed)
    hero_equity = equity["hero_equity"]
    pot = scenario.pot_bb
    stack = scenario.effective_stack_bb
    chosen_actions = actions or scenario.available_actions
    evs: dict[str, dict] = {}
    returns: list[float] = []
    for action in chosen_actions:
        lower = action.lower()
        cost = action_cost(action, pot, stack)
        fold_equity = 0.0
        if "bet" in lower or "raise" in lower or "all" in lower:
            fold_equity = max(0.02, min(0.62, (cost / max(pot + cost, 0.01)) * (1.05 - hero_equity)))
        if "fold" in lower:
            ev = 0.0
        elif "check" in lower:
            ev = hero_equity * pot
        elif "call" in lower:
            ev = hero_equity * (pot + cost) - (1 - hero_equity) * cost
        else:
            adjusted_equity = hero_equity
            overbet_penalty = 0.0
            if cost > pot * 0.5 and "all" not in lower:
                adjusted_equity = max(0.05, hero_equity - 0.03)
                overbet_penalty = cost * 0.12
            if "all" in lower and stack / max(pot, 0.01) > 4:
                adjusted_equity = max(0.05, hero_equity - 0.20)
                fold_equity = min(fold_equity, 0.08)
                overbet_penalty = stack * 0.015
            showdown_ev = adjusted_equity * (pot + cost) - (1 - adjusted_equity) * cost
            ev = fold_equity * pot + (1 - fold_equity) * showdown_ev
            ev -= overbet_penalty
        ci_width = 1.96 * equity["std_dev"] / max(1, scenario.rollouts**0.5) * max(pot + cost, 1)
        evs[action] = {
            "ev_bb": ev,
            "std_dev": equity["std_dev"] * max(pot + cost, 1),
            "confidence_interval": [ev - ci_width, ev + ci_width],
            "assumed_fold_equity": fold_equity,
            "investment_bb": cost,
        }
        returns.append(ev)
    return {
        "equity": equity,
        "ev_by_action": evs,
        "best_pure_action": max(evs.items(), key=lambda item: item[1]["ev_bb"])[0],
        "return_histogram": returns,
        "villain_range_assumption": {
            "range": inferred_range.range_text,
            "source": inferred_range.source,
            "confidence": inferred_range.confidence,
            "rationale": inferred_range.rationale,
        },
    }
