import pytest

from rooms.search import find_rooms, search_rooms


@pytest.mark.parametrize("seats", range(1, 13))
@pytest.mark.parametrize("building", [None, "A", "B", "C"])
def test_search_by_seats_and_building(rooms, seats, building):
    found = search_rooms(rooms, seats=seats, building=building)
    assert all(room.seats >= seats for room in found)
    if building:
        assert all(room.building == building for room in found)


@pytest.mark.parametrize("seats", [1, 2, 4, 6, 8, 10, 12])
def test_search_smallest_room_first(rooms, seats):
    found = search_rooms(rooms, seats=seats)
    assert [room.seats for room in found] == sorted(room.seats for room in found)


@pytest.mark.parametrize("whiteboard", [True, False])
@pytest.mark.parametrize("building", ["A", "B", "C"])
def test_search_by_whiteboard(rooms, whiteboard, building):
    found = search_rooms(rooms, building=building, whiteboard=whiteboard)
    assert all(room.whiteboard is whiteboard for room in found)


def test_search_finds_nothing_for_a_huge_group(rooms):
    assert search_rooms(rooms, seats=40) == []


def test_search_without_filters_returns_every_room(rooms):
    assert len(search_rooms(rooms)) == len(rooms)


def test_old_name_still_works(rooms):
    assert find_rooms(rooms, 8) == search_rooms(rooms, seats=8)
