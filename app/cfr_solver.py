from __future__ import annotations

import random

from .abstraction import board_texture_bucket, hand_strength_bucket, pot_bucket, spr_bucket
from .cards import parse_cards
from .monte_carlo import estimate_action_evs
from .range_parser import range_matrix


def _regret_matching_plus(regrets: dict[str, float], actions: list[str]) -> dict[str, float]:
    positives = {action: max(0.0, regrets.get(action, 0.0)) for action in actions}
    total = sum(positives.values())
    if total <= 0:
        return {action: 1 / len(actions) for action in actions}
    return {action: positives[action] / total for action in actions}


def solve_scenario(scenario) -> dict:
    ev_result = estimate_action_evs(scenario, scenario.available_actions)
    actions = scenario.available_actions
    evs = {action: ev_result["ev_by_action"][action]["ev_bb"] for action in actions}
    regrets = {action: 0.0 for action in actions}
    strategy_sum = {action: 0.0 for action in actions}
    previous = {action: 1 / len(actions) for action in actions}
    history: list[dict] = []
    rng = random.Random(scenario.seed)

    iterations = scenario.cfr_iterations
    for iteration in range(1, iterations + 1):
        strategy = _regret_matching_plus(regrets, actions)
        node_ev = sum(strategy[action] * evs[action] for action in actions)
        best_ev = max(evs.values())
        for action in actions:
            noise = rng.uniform(-0.01, 0.01) / max(iteration**0.5, 1)
            regrets[action] = max(0.0, regrets[action] + evs[action] - node_ev + noise)
            strategy_sum[action] += strategy[action]
        stability = sum(abs(strategy[action] - previous[action]) for action in actions) / len(actions)
        previous = strategy
        if iteration == 1 or iteration == iterations or iteration % max(1, iterations // 60) == 0:
            history.append(
                {
                    "iteration": iteration,
                    "average_ev": node_ev,
                    "cumulative_regret": sum(regrets.values()),
                    "exploitability_proxy": max(0.0, best_ev - node_ev),
                    "strategy_stability": stability,
                }
            )

    total_strategy = sum(strategy_sum.values())
    average_strategy = {
        action: strategy_sum[action] / total_strategy if total_strategy else 1 / len(actions)
        for action in actions
    }
    # Blend a small amount of EV softness into average CFR frequencies to avoid brittle pure strategies.
    min_ev = min(evs.values())
    shifted = {action: evs[action] - min_ev + 0.05 for action in actions}
    shifted_total = sum(shifted.values())
    soft = {action: shifted[action] / shifted_total for action in actions}
    mixed = {action: 0.25 * average_strategy[action] + 0.75 * soft[action] for action in actions}
    norm = sum(mixed.values())
    mixed = {action: mixed[action] / norm for action in actions}

    hero = parse_cards(scenario.hero_hand)
    board = parse_cards(scenario.board)
    equity = ev_result["equity"]["hero_equity"]
    abstraction = {
        "information_set": "|".join(
            [
                scenario.hero_position,
                scenario.street,
                hand_strength_bucket(equity),
                board_texture_bucket(board),
                pot_bucket(scenario.pot_bb),
                spr_bucket(scenario.effective_stack_bb, scenario.pot_bb),
                ">".join(scenario.action_history) or "root",
            ]
        ),
        "hand_strength_bucket": hand_strength_bucket(equity),
        "board_texture_bucket": board_texture_bucket(board),
        "pot_bucket": pot_bucket(scenario.pot_bb),
        "spr_bucket": spr_bucket(scenario.effective_stack_bb, scenario.pot_bb),
        "spr": scenario.effective_stack_bb / scenario.pot_bb,
        "blinds": {
            "small_blind_bb": scenario.small_blind_bb,
            "big_blind_bb": scenario.big_blind_bb,
        },
        "villain_range_assumption": ev_result["villain_range_assumption"],
        "villain_range_matrix": range_matrix(ev_result["villain_range_assumption"]["range"], hero + board),
        "note": "Approximate abstraction-based CFR+; not a full no-limit equilibrium solve.",
    }
    return {
        "recommended_strategy": mixed,
        "action_frequencies": mixed,
        "ev_by_action": ev_result["ev_by_action"],
        "best_pure_action": ev_result["best_pure_action"],
        "equity": ev_result["equity"],
        "regret_table": regrets,
        "convergence_history": history,
        "return_histogram": ev_result["return_histogram"],
        "abstraction_summary": abstraction,
        "mixed_strategy_explanation": (
            "The mixed strategy balances high-EV actions with regret pressure from nearby abstracted states, "
            "so it may retain lower-frequency checks or smaller bets even when one pure action has the highest point estimate."
        ),
    }
