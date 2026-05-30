import csv
from datetime import datetime
from collections import defaultdict


OPEN_BY = "08:00"
CLOSE_BY = "19:00"
MAX_WEEKLY_HOURS = 40
MIN_DAILY_STAFF = 2


def parse_time(t):
    return datetime.strptime(t, "%H:%M")


def load_availability(path):
    availability = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row.get("employee") or not row.get("day"):
                continue
            employee = row["employee"].strip()
            day = row["day"].strip()
            availability[employee][day] = {
                "start": row["available_start"].strip(),
                "end": row["available_end"].strip(),
                "roles": [r.strip() for r in row["roles"].split(",")],
            }
    return availability


def load_schedule(path):
    shifts = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row.get("employee") or not row.get("date"):
                continue
            try:
                date = datetime.strptime(row["date"].strip(), "%Y-%m-%d")
            except ValueError:
                print(f"  Warning: skipping row with bad date: {row}")
                continue
            shifts.append({
                "employee": row["employee"].strip(),
                "date": date,
                "day": date.strftime("%A"),
                "start": row["start_time"].strip(),
                "end": row["end_time"].strip(),
                "role": row["role"].strip(),
            })
    return shifts


def check_availability(schedule, availability):
    issues = []
    for shift in schedule:
        emp = shift["employee"]
        day = shift["day"]

        if emp not in availability or day not in availability[emp]:
            issues.append(
                f"{emp} is not available on {day} ({shift['date'].strftime('%Y-%m-%d')}) "
                f"but is scheduled {shift['start']}-{shift['end']}"
            )
            continue

        avail = availability[emp][day]
        shift_start = parse_time(shift["start"])
        shift_end = parse_time(shift["end"])
        avail_start = parse_time(avail["start"])
        avail_end = parse_time(avail["end"])

        if shift_start < avail_start or shift_end > avail_end:
            issues.append(
                f"{emp} on {shift['date'].strftime('%Y-%m-%d')} ({day}): "
                f"scheduled {shift['start']}-{shift['end']} "
                f"but only available {avail['start']}-{avail['end']}"
            )

    return issues


def check_role_conflicts(schedule, availability):
    issues = []
    for shift in schedule:
        emp = shift["employee"]
        day = shift["day"]

        if emp not in availability or day not in availability[emp]:
            continue  # already caught in availability check

        allowed = availability[emp][day]["roles"]
        if shift["role"] not in allowed:
            issues.append(
                f"{emp} on {shift['date'].strftime('%Y-%m-%d')}: "
                f"assigned role '{shift['role']}' but qualified for: {', '.join(allowed)}"
            )

    return issues


def check_overlapping_shifts(schedule):
    issues = []
    by_emp_date = defaultdict(list)

    for shift in schedule:
        key = (shift["employee"], shift["date"].date())
        by_emp_date[key].append(shift)

    for (emp, date), shifts in by_emp_date.items():
        if len(shifts) < 2:
            continue
        shifts.sort(key=lambda s: parse_time(s["start"]))
        for i in range(len(shifts) - 1):
            if parse_time(shifts[i + 1]["start"]) < parse_time(shifts[i]["end"]):
                issues.append(
                    f"{emp} on {date}: overlapping shifts "
                    f"{shifts[i]['start']}-{shifts[i]['end']} "
                    f"and {shifts[i+1]['start']}-{shifts[i+1]['end']}"
                )

    return issues


def check_weekly_hours(schedule):
    # assumes all shifts in the file belong to the same week
    issues = []
    totals = defaultdict(float)

    for shift in schedule:
        start = parse_time(shift["start"])
        end = parse_time(shift["end"])
        totals[shift["employee"]] += (end - start).seconds / 3600

    for emp, hours in totals.items():
        if hours > MAX_WEEKLY_HOURS:
            issues.append(
                f"{emp} is scheduled for {hours:.1f} hours this week (limit: {MAX_WEEKLY_HOURS}h)"
            )

    return issues


def check_daily_coverage(schedule):
    issues = []
    by_date = defaultdict(list)

    for shift in schedule:
        by_date[shift["date"].date()].append(shift)

    for date, shifts in sorted(by_date.items()):
        if len(shifts) < MIN_DAILY_STAFF:
            day_name = date.strftime("%A")
            issues.append(
                f"{date} ({day_name}): only {len(shifts)} shift(s) scheduled "
                f"(minimum: {MIN_DAILY_STAFF})"
            )

    return issues


def check_opening_closing(schedule):
    issues = []
    open_threshold = parse_time(OPEN_BY)
    close_threshold = parse_time(CLOSE_BY)

    by_date = defaultdict(list)
    for shift in schedule:
        by_date[shift["date"].date()].append(shift)

    for date, shifts in sorted(by_date.items()):
        day_name = date.strftime("%A")

        has_opener = any(parse_time(s["start"]) <= open_threshold for s in shifts)
        has_closer = any(parse_time(s["end"]) >= close_threshold for s in shifts)

        if not has_opener:
            issues.append(
                f"{date} ({day_name}): no opening coverage — "
                f"no one starts at or before {OPEN_BY}"
            )
        if not has_closer:
            issues.append(
                f"{date} ({day_name}): no closing coverage — "
                f"no one works until {CLOSE_BY}"
            )

    return issues
