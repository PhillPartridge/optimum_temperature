from door_cache import load_cached_door_state


def to_open_door(internal_temp: float, external_temp: float, is_open: bool) -> bool:
    if not is_temp_high_enough():
        return False

    delta: float = internal_temp - external_temp

    if delta >= 1:
        return False

    if delta <= -1:
        return True


def is_door_open() -> bool:
    door_state: dict = load_cached_door_state()
    if not door_state:
        return False
    return door_state["is_open"]


def is_temp_high_enough():
    pass
    # we need to think about he forecast
    # if forecast is low who cares?
