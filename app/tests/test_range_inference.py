from app.models import Scenario
from app.range_inference import infer_villain_range


def test_infers_range_when_villain_range_is_blank():
    scenario = Scenario(
        hero_hand=["Ah", "Kh"],
        board=["Qh", "7h", "2c"],
        villain_range="",
        action_history=["Villain checks"],
        street="flop",
    )

    inferred = infer_villain_range(scenario)

    assert inferred.source == "inferred"
    assert inferred.range_text
    assert "22+" in inferred.range_text


def test_explicit_range_wins_when_present():
    scenario = Scenario(hero_hand=["Ah", "Kh"], villain_range="TT+, AQs+")

    inferred = infer_villain_range(scenario)

    assert inferred.source == "user"
    assert inferred.range_text == "TT+, AQs+"


def test_all_in_history_tightens_range():
    scenario = Scenario(hero_hand=["Ah", "Kh"], villain_range="", action_history=["raise", "all-in"])

    inferred = infer_villain_range(scenario)

    assert inferred.source == "inferred"
    assert inferred.range_text == "TT+, AQs+, AKo"
