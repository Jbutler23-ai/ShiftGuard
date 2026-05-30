import pytest
from datetime import datetime
from checker import (
    check_availability,
    check_role_conflicts,
    check_overlapping_shifts,
    check_weekly_hours,
    check_opening_closing,
)


def make_shift(employee, date_str, start, end, role):
    date = datetime.strptime(date_str, "%Y-%m-%d")
    return {
        "employee": employee,
        "date": date,
        "day": date.strftime("%A"),
        "start": start,
        "end": end,
        "role": role,
    }


AVAILABILITY = {
    "Alice": {
        "Monday": {"start": "08:00", "end": "16:00", "roles": ["cashier", "floor"]},
        "Friday": {"start": "09:00", "end": "17:00", "roles": ["cashier"]},
    },
    "Bob": {
        "Monday": {"start": "12:00", "end": "20:00", "roles": ["barista"]},
    },
}


def test_availability_conflict_starts_early():
    shift = make_shift("Alice", "2024-01-15", "07:00", "15:00", "cashier")
    issues = check_availability([shift], AVAILABILITY)
    assert len(issues) == 1
    assert "Alice" in issues[0]


def test_availability_no_conflict():
    shift = make_shift("Alice", "2024-01-15", "08:00", "16:00", "cashier")
    issues = check_availability([shift], AVAILABILITY)
    assert len(issues) == 0


def test_availability_day_not_listed():
    # Bob is not available on Tuesday
    shift = make_shift("Bob", "2024-01-16", "10:00", "18:00", "barista")
    issues = check_availability([shift], AVAILABILITY)
    assert len(issues) == 1


def test_role_conflict():
    # Alice can't do barista on Friday
    shift = make_shift("Alice", "2024-01-19", "09:00", "17:00", "barista")
    issues = check_role_conflicts([shift], AVAILABILITY)
    assert len(issues) == 1
    assert "barista" in issues[0]


def test_role_no_conflict():
    shift = make_shift("Alice", "2024-01-19", "09:00", "17:00", "cashier")
    issues = check_role_conflicts([shift], AVAILABILITY)
    assert len(issues) == 0


def test_overlapping_shifts():
    s1 = make_shift("Alice", "2024-01-15", "08:00", "14:00", "cashier")
    s2 = make_shift("Alice", "2024-01-15", "12:00", "18:00", "floor")
    issues = check_overlapping_shifts([s1, s2])
    assert len(issues) == 1


def test_no_overlap():
    s1 = make_shift("Alice", "2024-01-15", "08:00", "14:00", "cashier")
    s2 = make_shift("Alice", "2024-01-15", "14:00", "20:00", "floor")
    issues = check_overlapping_shifts([s1, s2])
    assert len(issues) == 0


def test_weekly_hours_over_limit():
    # 5 days x 9 hours = 45h
    shifts = [make_shift("Alice", f"2024-01-{15 + i}", "08:00", "17:00", "cashier") for i in range(5)]
    issues = check_weekly_hours(shifts)
    assert len(issues) == 1
    assert "Alice" in issues[0]


def test_weekly_hours_under_limit():
    # 4 days x 8 hours = 32h
    shifts = [make_shift("Alice", f"2024-01-{15 + i}", "08:00", "16:00", "cashier") for i in range(4)]
    issues = check_weekly_hours(shifts)
    assert len(issues) == 0


def test_opening_not_covered():
    # starts at 09:00, after the 08:00 threshold
    shifts = [make_shift("Alice", "2024-01-15", "09:00", "17:00", "cashier")]
    issues = check_opening_closing(shifts)
    assert any("opening" in i for i in issues)


def test_closing_not_covered():
    # ends at 15:00, before the 19:00 threshold
    shifts = [make_shift("Alice", "2024-01-15", "07:00", "15:00", "cashier")]
    issues = check_opening_closing(shifts)
    assert any("closing" in i for i in issues)
