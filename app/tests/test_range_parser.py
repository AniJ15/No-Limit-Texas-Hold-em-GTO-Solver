from app.cards import parse_cards
from app.range_parser import parse_range


def labels(combos):
    return {combo.label for combo in combos}


def test_pair_plus_range_expands():
    combos = parse_range("QQ+")
    assert len(combos) == 18


def test_suited_plus_range_expands():
    combos = parse_range("A2s+")
    assert len(combos) == 48


def test_offsuit_plus_range_expands():
    combos = parse_range("ATo+")
    assert len(combos) == 48


def test_exact_combo_and_blockers():
    assert len(parse_range("AhKh")) == 1
    blocked = parse_cards(["Ah"])
    assert len(parse_range("AhKh", blocked)) == 0
