import pytest

from config import load_config


@pytest.mark.parametrize("section", ["server", "db", "mail", "payments", "booking"])
def test_config_has_section(section):
    assert section in load_config()


def test_config_is_read_once():
    assert load_config() is load_config()


def test_opening_hours_make_sense(opening_hours):
    open_hour, close_hour = opening_hours
    assert 0 <= open_hour < close_hour <= 24
