"""Finding rooms."""
import warnings


def search_rooms(rooms, seats=1, building=None, whiteboard=None):
    """Rooms with at least `seats` seats, smallest first."""
    found = []
    for room in rooms:
        if room.seats < seats:
            continue
        if building is not None and room.building != building:
            continue
        if whiteboard is not None and room.whiteboard != whiteboard:
            continue
        found.append(room)
    return sorted(found, key=lambda room: (room.seats, room.id))


def find_rooms(rooms, min_seats):
    """Old name for search_rooms. Kept for the mobile app."""
    warnings.warn("find_rooms() is deprecated, use search_rooms()", DeprecationWarning, stacklevel=2)
    return search_rooms(rooms, seats=min_seats)
