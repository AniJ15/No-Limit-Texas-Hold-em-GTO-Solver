from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from .cards import Card, RANKS, all_two_card_combos, card_strings, parse_card

ORDER = "AKQJT98765432"
RANK_INDEX = {rank: index for index, rank in enumerate(ORDER)}


@dataclass(frozen=True)
class WeightedCombo:
    cards: tuple[Card, Card]
    weight: float = 1.0

    @property
    def label(self) -> str:
        return " ".join(card_strings(list(self.cards)))


def _rank_between(high: str, low_start: str, low_end: str) -> list[str]:
    start = RANK_INDEX[low_start]
    end = RANK_INDEX[low_end]
    return [rank for rank in ORDER[start : end + 1] if rank != high]


def _pair_labels(token: str) -> set[str]:
    if "-" in token:
        left, right = token.split("-", 1)
        a, b = left[0], right[0]
        start, end = sorted([RANK_INDEX[a], RANK_INDEX[b]])
        return {f"{rank}{rank}" for rank in ORDER[start : end + 1]}
    if token.endswith("+"):
        rank = token[0]
        return {f"{candidate}{candidate}" for candidate in ORDER[: RANK_INDEX[rank] + 1]}
    return {token[:2]}


def _unpaired_labels(token: str) -> set[str]:
    plus = token.endswith("+")
    body = token[:-1] if plus else token
    suitedness = body[-1].lower()
    body = body[:-1]
    high, low = body[0], body[1]
    labels: set[str] = set()
    if plus:
        lows = _rank_between(high, ORDER[RANK_INDEX[high] + 1], low)
        for candidate in lows:
            labels.add(f"{high}{candidate}{suitedness}")
        return labels
    if "-" in token:
        left, right = token.split("-", 1)
        high = left[0]
        for candidate in _rank_between(high, left[1], right[1]):
            labels.add(f"{high}{candidate}{suitedness}")
        return labels
    return {token}


def _combo_label(card_a: Card, card_b: Card) -> str:
    ranks = sorted([card_a.rank, card_b.rank], key=lambda rank: RANK_INDEX[rank])
    if ranks[0] == ranks[1]:
        return f"{ranks[0]}{ranks[1]}"
    suitedness = "s" if card_a.suit == card_b.suit else "o"
    return f"{ranks[0]}{ranks[1]}{suitedness}"


def _labels_for_token(raw: str) -> set[str]:
    token = raw.strip().replace("10", "T").upper()
    if not token:
        return set()
    if len(token) == 4 and token[1].lower() in "cdhs" and token[3].lower() in "cdhs":
        return {token[0].upper() + token[1].lower() + token[2].upper() + token[3].lower()}
    token = token[:-1] + token[-1].lower() if token[-1] in "SsOo" else token
    if token[0] == token[1]:
        return _pair_labels(token)
    return _unpaired_labels(token)


def parse_range(range_text: str, blocked: list[Card] | None = None) -> list[WeightedCombo]:
    blocked_set = set(blocked or [])
    labels: set[str] = set()
    exact: set[tuple[Card, Card]] = set()
    for raw in range_text.split(","):
        raw = raw.strip()
        if not raw:
            continue
        token_labels = _labels_for_token(raw)
        for label in token_labels:
            if len(label) == 4 and label[1] in "cdhs" and label[3] in "cdhs":
                cards = tuple(sorted((parse_card(label[:2]), parse_card(label[2:]))))
                exact.add(cards)  # type: ignore[arg-type]
            else:
                labels.add(label)

    combos: list[WeightedCombo] = []
    seen: set[tuple[Card, Card]] = set()
    for card_a, card_b in all_two_card_combos(list(blocked_set)):
        combo = tuple(sorted((card_a, card_b)))
        if combo in exact or _combo_label(card_a, card_b) in labels:
            if card_a not in blocked_set and card_b not in blocked_set and combo not in seen:
                combos.append(WeightedCombo(combo))  # type: ignore[arg-type]
                seen.add(combo)
    return combos


def range_matrix(range_text: str, blocked: list[Card] | None = None) -> dict[str, int]:
    counts = {label: 0 for label in _matrix_labels()}
    for combo in parse_range(range_text, blocked):
        label = _combo_label(*combo.cards)
        counts[label] = counts.get(label, 0) + 1
    return counts


def _matrix_labels() -> list[str]:
    labels: list[str] = []
    for row, rank_a in enumerate(ORDER):
        for col, rank_b in enumerate(ORDER):
            if row == col:
                labels.append(f"{rank_a}{rank_b}")
            elif row < col:
                labels.append(f"{rank_a}{rank_b}s")
            else:
                labels.append(f"{rank_b}{rank_a}o")
    return labels
