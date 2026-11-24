"""Dates as people type them: DD/MM/YYYY."""
from datetime import date

DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def parse_date(text):
    """Parse a date written as DD/MM/YYYY."""
    day, month, year = (int(part) for part in text.strip().split("/"))
    if not 1 <= month <= 12:
        raise ValueError(f"bad month: {month}")
    if not 1 <= day <= DAYS_IN_MONTH[month - 1]:
        raise ValueError(f"bad day: {day}")
    return date(year, month, day)


def format_date(d):
    """Write a date as DD/MM/YYYY."""
    return f"{d.day:02d}/{d.month:02d}/{d.year}"
