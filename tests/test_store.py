import pytest

import api
from db import Store


def test_get_booking_returns_the_stored_booking(make_booking):
    booking = api.store.add(make_booking())
    assert api.store.get_booking(booking.id) is booking


def test_get_booking_unknown_id_raises_keyerror():
    with pytest.raises(KeyError, match="B99999"):
        Store().get_booking("B99999")
