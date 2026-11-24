"""Demo data: someone else's booking, and a week with the big room full."""
import common
import api
from jobs import mailer
from payments import pay

WEEK = ["29/11/2026", "30/11/2026", "01/12/2026", "02/12/2026",
        "03/12/2026", "04/12/2026", "05/12/2026"]
FULL_DAY = [(8, 12), (12, 16), (16, 20), (20, 22)]


def seed():
    """Reset roombook, then add the demo bookings. Returns how many."""
    common.reset()
    # B00001: not ours. Demo 4 tries to cancel it.
    api.create_booking(common.OTHER, "A101", "30/11/2026", 10, 12)
    # B110 is the only room for 12. It is full all week (demo 5).
    for day in WEEK:
        for start, end in FULL_DAY:
            api.create_booking(common.OTHER, "B110", day, start, end)
    # The demos start with no charges and no mail.
    pay.gateway.charges.clear()
    mailer.outbox.clear()
    return len(api.store.bookings)


def main():
    print(f"Seeded {seed()} bookings.")


if __name__ == "__main__":
    main()
