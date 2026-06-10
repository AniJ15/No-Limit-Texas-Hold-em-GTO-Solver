from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

RANKS = "23456789TJQKA"
SUITS = "cdhs"
RANK_VALUE = {rank: index + 2 for index, rank in enumerate(RANKS)}
VALUE_RANK = {value: rank for rank, value in RANK_VALUE.items()}


@dataclass(frozen=True, order=True)
class Card:
    rank: str
    suit: str

    @property
    def value(self) -> int:
        return RANK_VALUE[self.rank]

    def __str__(self) -> str:
        return f"{self.rank}{self.suit}"


def parse_card(text: str) -> Card:
    token = text.strip()
    if len(token) != 2:
        raise ValueError(f"Invalid card '{text}'")
    rank = token[0].upper()
    suit = token[1].lower()
    if rank not in RANKS or suit not in SUITS:
        raise ValueError(f"Invalid card '{text}'")
    return Card(rank, suit)


def parse_cards(text: str | list[str]) -> list[Card]:
    if isinstance(text, list):
        tokens = text
    else:
        tokens = text.replace(",", " ").split()
    cards = [parse_card(token) for token in tokens if token.strip()]
    ensure_unique(cards)
    return cards


def deck() -> list[Card]:
    return [Card(rank, suit) for rank in RANKS for suit in SUITS]


def ensure_unique(cards: list[Card]) -> None:
    if len(cards) != len(set(cards)):
        raise ValueError("Duplicate cards are not allowed")


def remaining_deck(blocked: list[Card]) -> list[Card]:
    blocked_set = set(blocked)
    return [card for card in deck() if card not in blocked_set]


def card_strings(cards: list[Card]) -> list[str]:
    return [str(card) for card in cards]


def all_two_card_combos(blocked: list[Card] | None = None) -> list[tuple[Card, Card]]:
    blocked_set = set(blocked or [])
    return [
        combo
        for combo in combinations(deck(), 2)
        if combo[0] not in blocked_set and combo[1] not in blocked_set
    ]
