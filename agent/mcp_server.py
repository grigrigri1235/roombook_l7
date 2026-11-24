"""An MCP server with one roombook tool. 07_mcp.py starts it."""
from mcp.server.fastmcp import FastMCP

import common  # adds src/ to the path
import api

mcp = FastMCP("rooms", log_level="WARNING")


@mcp.tool()
def list_rooms(
        seats: int = 1,
        whiteboard: bool = False) -> str:
    """Rooms with at least `seats` seats.
    Set whiteboard=True for a whiteboard."""
    rooms = api.list_rooms(
        seats, whiteboard=whiteboard or None)
    lines = []
    for r in rooms:
        line = f"{r.id}: {r.seats} seats"
        if r.whiteboard:
            line += ", whiteboard"
        lines.append(line)
    return "\n".join(lines)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
