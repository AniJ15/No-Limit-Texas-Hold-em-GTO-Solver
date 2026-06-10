from __future__ import annotations

from dataclasses import dataclass


DEFAULT_RANGE = "22+, A2s+, K2s+, Q5s+, J7s+, T7s+, 97s+, 86s+, 75s+, 64s+, 54s, A2o+, K7o+, Q9o+, J9o+, T9o"
WIDE_DEFEND_RANGE = "22+, A2s+, K2s+, Q4s+, J6s+, T6s+, 96s+, 85s+, 75s+, 64s+, 54s, A2o+, K5o+, Q8o+, J8o+, T8o+, 98o"
STANDARD_CONTINUE_RANGE = "22+, A2s+, KTs+, QTs+, JTs, T9s, 98s, ATo+, KQo"
AGGRESSIVE_RANGE = "66+, A8s+, KTs+, QJs, JTs, AQo+, KQo"
VERY_TIGHT_RANGE = "TT+, AQs+, AKo"
POSTFLOP_PASSIVE_RANGE = "22+, A2s+, K9s+, QTs+, JTs, T9s, 98s, AJo+, KQo"


@dataclass(frozen=True)
class InferredRange:
    range_text: str
    source: str
    confidence: str
    rationale: str


def infer_villain_range(scenario) -> InferredRange:
    explicit = (getattr(scenario, "villain_range", None) or "").strip()
    if explicit:
        return InferredRange(
            range_text=explicit,
            source="user",
            confidence="high",
            rationale="Using the explicit villain range supplied with the scenario.",
        )

    actions = " ".join(getattr(scenario, "action_history", [])).lower()
    street = getattr(scenario, "street", "preflop").lower()
    hero_position = getattr(scenario, "hero_position", "Button").lower()
    stack = float(getattr(scenario, "effective_stack_bb", 100))

    raises = actions.count("raise") + actions.count("3bet") + actions.count("3-bet")
    jams = any(token in actions for token in ["jam", "all-in", "all in", "shove"])
    bet_or_raise = any(token in actions for token in ["bet", "raise", "3bet", "3-bet", "4bet", "4-bet"])
    passive = any(token in actions for token in ["check", "call", "limp"])

    if jams or "4bet" in actions or "4-bet" in actions or raises >= 2:
        return InferredRange(
            VERY_TIGHT_RANGE,
            "inferred",
            "medium",
            "Heavy preflop pressure or an all-in action narrows Villain to a value-heavy continuing range.",
        )
    if "3bet" in actions or "3-bet" in actions or raises == 1:
        return InferredRange(
            AGGRESSIVE_RANGE,
            "inferred",
            "medium",
            "A raise or 3-bet in the history shifts Villain toward stronger pairs, broadways, and suited aces.",
        )
    if street != "preflop" and bet_or_raise:
        return InferredRange(
            STANDARD_CONTINUE_RANGE,
            "inferred",
            "low-medium",
            "Postflop aggression is modeled as a condensed continuing range for this abstraction.",
        )
    if street != "preflop" and passive:
        return InferredRange(
            POSTFLOP_PASSIVE_RANGE,
            "inferred",
            "low-medium",
            "Passive postflop action keeps Villain wider but removes many weakest offsuit holdings.",
        )
    if hero_position in {"button", "small blind", "sb"}:
        return InferredRange(
            WIDE_DEFEND_RANGE if stack >= 25 else STANDARD_CONTINUE_RANGE,
            "inferred",
            "low",
            "With Hero on the button, Villain is treated as the big blind defending a heads-up range.",
        )
    return InferredRange(
        DEFAULT_RANGE,
        "inferred",
        "low",
        "With no explicit range or strong action signal, Villain is assigned a broad heads-up baseline range.",
    )
