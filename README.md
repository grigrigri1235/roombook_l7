# roombook

Book a study room on campus and pay for it.

## Run it

    pip install -r requirements.txt
    python -m pytest          # run the tests
    python src/server.py      # start the API on the port in config/default.json

## The API

| Method | Path | What it does |
| --- | --- | --- |
| GET | /rooms | Find rooms by seats, building or whiteboard |
| GET | /rooms/{id}/free | Free hours for a room on one day |
| POST | /bookings | Book a room and pay |
| POST | /bookings/{id}/cancel | Cancel a booking and refund |

## Waitlist

Room taken? Join its waitlist. When the booking is cancelled, the next person in line gets an email.

## Contributing

Open a pull request. CI must be green before merge.
