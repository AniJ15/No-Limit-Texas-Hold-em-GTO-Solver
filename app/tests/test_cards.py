import pytest

from app.cards import deck, parse_card, parse_cards


def test_parse_card_normalizes_rank_and_suit():
    card = parse_card("Ah")
    assert card.rank == "A"
    assert card.suit == "h"
    assert str(card) == "Ah"


def test_parse_cards_rejects_duplicates():
    with pytest.raises(ValueError):
        parse_cards(["Ah", "Ah"])


def test_deck_has_52_unique_cards():
    cards = deck()
    assert len(cards) == 52
    assert len(set(cards)) == 52
