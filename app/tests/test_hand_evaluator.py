from app.cards import parse_cards
from app.hand_evaluator import HAND_NAMES, evaluate


def rank_name(cards: str) -> str:
    return HAND_NAMES[evaluate(parse_cards(cards))[0]]


def test_high_card():
    assert rank_name("Ah Kd 9s 5c 2h") == "high card"


def test_pair():
    assert rank_name("Ah Ad 9s 5c 2h") == "pair"


def test_two_pair():
    assert rank_name("Ah Ad 9s 9c 2h") == "two pair"


def test_trips():
    assert rank_name("Ah Ad As 9c 2h") == "trips"


def test_straight():
    assert rank_name("Ah Kd Qs Jc Th") == "straight"


def test_wheel_straight():
    assert rank_name("Ah 2d 3s 4c 5h") == "straight"


def test_flush():
    assert rank_name("Ah Kh 9h 5h 2h") == "flush"


def test_full_house():
    assert rank_name("Ah Ad As 9c 9h") == "full house"


def test_quads():
    assert rank_name("Ah Ad As Ac 9h") == "quads"


def test_straight_flush():
    assert rank_name("Ah Kh Qh Jh Th") == "straight flush"


def test_seven_card_best_hand():
    assert rank_name("Ah Kh Qh Jh Th 2c 3d") == "straight flush"
