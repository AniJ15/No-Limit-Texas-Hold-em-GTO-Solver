from __future__ import annotations

from collections import Counter

from .cards import Card


def hand_strength_bucket(equity: float) -> str:
    if equity < 0.35:
        return "trash"
    if equity < 0.48:
        return "weak"
    if equity < 0.60:
        return "medium"
    if equity < 0.75:
        return "strong"
    return "nutted"


def board_texture_bucket(board: list[Card]) -> str:
    if len(board) < 3:
        return "preflop"
    suits = Counter(card.suit for card in board)
    ranks = sorted({card.value for card in board})
    if len(ranks) < len(board):
        return "paired"
    if max(suits.values()) >= 3:
        return "monotone"
    if max(suits.values()) == 2:
        return "two-tone"
    if len(ranks) >= 3 and max(ranks) - min(ranks) <= 5:
        return "connected"
    if max(ranks) >= 12:
        return "high-card"
    return "dry"


def pot_bucket(pot_bb: float) -> str:
    if pot_bb < 6:
        return "small"
    if pot_bb < 20:
        return "medium"
    return "large"


def spr_bucket(stack_bb: float, pot_bb: float) -> str:
    spr = stack_bb / max(pot_bb, 0.01)
    if spr < 1:
        return "jammed"
    if spr < 3:
        return "low"
    if spr < 8:
        return "medium"
    return "deep"
