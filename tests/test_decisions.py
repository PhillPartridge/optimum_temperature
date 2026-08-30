from constants import Rules
from decisions import to_open_door

RULES = Rules()


def test_opens_when_cooler_outside():
    # 28 in, 20 out - let the heat out
    assert to_open_door(28.0, 20.0, is_open=False) is True


def test_closes_when_hotter_outside():
    # 20 in, 28 out - opening up would only drag heat in
    assert to_open_door(20.0, 28.0, is_open=True) is False


def test_deadband_keeps_the_door_shut():
    # only 0.5 between them, so don't start advising changes
    assert to_open_door(20.0, 19.5, is_open=False) is False


def test_deadband_keeps_the_door_open():
    # same tiny gap, but this time we're already open - stay open
    assert to_open_door(20.0, 19.5, is_open=True) is True


def test_floor_beats_a_much_cooler_outside():
    # 12 degrees colder outside would normally open, but the house is already
    # below the floor and we don't want it any colder
    assert to_open_door(17.0, 5.0, is_open=True) is False


def test_floor_is_inclusive():
    assert to_open_door(RULES.min_internal_temp, 5.0, is_open=True) is False


def test_just_above_the_floor_behaves_normally():
    assert to_open_door(RULES.min_internal_temp + 0.5, 10.0, is_open=False) is True
