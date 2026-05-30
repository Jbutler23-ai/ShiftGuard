import os
import sys
from checker import (
    load_availability,
    load_schedule,
    check_availability,
    check_role_conflicts,
    check_overlapping_shifts,
    check_weekly_hours,
    check_daily_coverage,
    check_opening_closing,
)

AVAILABILITY_FILE = os.path.join("data", "availability.csv")
SCHEDULE_FILE = os.path.join("data", "schedule.csv")


def print_section(title, issues):
    print(f"\n  {title}")
    print("  " + "-" * len(title))
    if issues:
        for issue in issues:
            print(f"    [!] {issue}")
    else:
        print("    No issues found.")


def main():
    print("\nShiftGuard — Schedule Conflict Checker")
    print("=" * 40)

    try:
        availability = load_availability(AVAILABILITY_FILE)
        schedule = load_schedule(SCHEDULE_FILE)
    except FileNotFoundError as e:
        print(f"\nError: could not find file — {e}")
        print("Make sure you're running this from the project root directory.")
        sys.exit(1)

    if not schedule:
        print("\nNo shifts found in schedule file. Nothing to check.")
        sys.exit(0)

    employee_count = len(set(s["employee"] for s in schedule))
    print(f"\nLoaded {len(schedule)} shifts for {employee_count} employees.")

    checks = {
        "Availability Conflicts": check_availability(schedule, availability),
        "Role Conflicts": check_role_conflicts(schedule, availability),
        "Overlapping Shifts": check_overlapping_shifts(schedule),
        "Weekly Hour Limit": check_weekly_hours(schedule),
        "Daily Staffing": check_daily_coverage(schedule),
        "Opening / Closing Coverage": check_opening_closing(schedule),
    }

    print("\n--- Conflict Report ---")

    total = 0
    for title, issues in checks.items():
        print_section(title, issues)
        total += len(issues)

    print("\n" + "=" * 40)
    if total == 0:
        print("No conflicts found. Schedule looks good.")
    else:
        print(f"Total issues found: {total}")
    print()


if __name__ == "__main__":
    main()
