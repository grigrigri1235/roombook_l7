"""Waitlist: users who want a room that is already taken."""

_lines = {}  # (room_id, day) -> users, in the order they joined


def join(user, room_id, day):
    """Put `user` in line for the room on `day`. Returns their place (1 = next)."""
    line = _lines.setdefault((room_id, day), [])
    if user not in line:
        line.append(user)
    return line.index(user) + 1


def waiting(room_id, day):
    """Users in line for the room on `day`, next first."""
    return list(_lines.get((room_id, day), []))


def next_in_line(room_id, day):
    """Remove and return the user to offer a freed room to, or None."""
    line = _lines.get((room_id, day))
    if not line:
        return None
    return line.pop()


def clear():
    """Empty every line (the tests call this)."""
    _lines.clear()
