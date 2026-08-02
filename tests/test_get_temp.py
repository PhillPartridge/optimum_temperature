from unittest.mock import patch, MagicMock
from get_temp import get_external_temp, get_internal_temp


def test_get_internal_temp_hardcoded():
    assert get_internal_temp() == 20


def test_get_external_temp():
    pass
