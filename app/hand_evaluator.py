from __future__ import annotations

from collections import Counter
from itertools import combinations

from .cards import Card

HAND_NAMES = {
    8: "straight flush",
    7: "quads",
    6: "full house",
    5: "flush",
    4: "straight",
    3: "trips",
    2: "two pair",
    1: "pair",
    0: "high card",
}


def _straight_high(values: list[int]) -> int | None:
    unique = sorted(set(values), reverse=True)
    if 14 in unique:
        unique.append(1)
    for index in range(len(unique) - 4):
        window = unique[index : index + 5]
        if window[0] - window[4] == 4 and len(window) == 5:
            return window[0]
    return None


def evaluate_five(cards: list[Card]) -> tuple[int, tuple[int, ...]]:
    if len(cards) != 5:
        raise ValueError("evaluate_five requires exactly five cards")

    values = sorted((card.value for card in cards), reverse=True)
    counts = Counter(values)
    groups = sorted(counts.items(), key=lambda item: (item[1], item[0]), reverse=True)
    flush = len({card.suit for card in cards}) == 1
    straight = _straight_high(values)

    if flush and straight:
        return (8, (straight,))
    if groups[0][1] == 4:
        quad = groups[0][0]
        kicker = max(value for value in values if value != quad)
        return (7, (quad, kicker))
    if groups[0][1] == 3 and groups[1][1] == 2:
        return (6, (groups[0][0], groups[1][0]))
    if flush:
        return (5, tuple(values))
    if straight:
        return (4, (straight,))
    if groups[0][1] == 3:
        trips = groups[0][0]
        kickers = sorted((value for value in values if value != trips), reverse=True)
        return (3, (trips, *kickers))
    if groups[0][1] == 2 and groups[1][1] == 2:
        pairs = sorted([groups[0][0], groups[1][0]], reverse=True)
        kicker = max(value for value in values if value not in pairs)
        return (2, (*pairs, kicker))
    if groups[0][1] == 2:
        pair = groups[0][0]
        kickers = sorted((value for value in values if value != pair), reverse=True)
        return (1, (pair, *kickers))
    return (0, tuple(values))


def evaluate(cards: list[Card]) -> tuple[int, tuple[int, ...]]:
    if len(cards) < 5 or len(cards) > 7:
        raise ValueError("Can evaluate only 5, 6, or 7 cards")
    return max(evaluate_five(list(combo)) for combo in combinations(cards, 5))


def compare(hero: list[Card], villain: list[Card], board: list[Card]) -> int:
    hero_score = evaluate(hero + board)
    villain_score = evaluate(villain + board)
    return (hero_score > villain_score) - (hero_score < villain_score)


def hand_name(cards: list[Card]) -> str:
    return HAND_NAMES[evaluate(cards)[0]]
