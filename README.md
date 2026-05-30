# ShiftGuard

A command-line schedule conflict checker for small teams. You give it two CSV files — employee availability and a weekly schedule — and it tells you what's wrong.

## Why I made this

I kept reading about small business owners managing schedules in Excel or Google Sheets and running into the same problems: someone scheduled on their day off, a shift assigned to an employee who doesn't know that role, one person somehow working 50 hours. Most scheduling software is either overkill or expensive for a 10-person team. This felt like a real problem worth solving with a script.

## What it checks

- Employee scheduled outside their stated availability
- Employee assigned a role they're not qualified for
- Same employee scheduled for two overlapping shifts
- Employee exceeding 40 hours in the week
- A day with fewer than the minimum number of staff
- No one scheduled to open or close the store

## Setup

No external packages needed to run the script. Just Python 3.

```bash
git clone https://github.com/Jbutler23-ai/ShiftGuard.git
cd ShiftGuard
python shiftguard.py
```

To run the tests:

```bash
pip install pytest
pytest tests/
```

## File structure

```
ShiftGuard/
├── shiftguard.py          # entry point — run this
├── checker.py             # all conflict-checking logic
├── data/
│   ├── availability.csv   # who's available when, and what roles they can work
│   └── schedule.csv       # the weekly schedule to check
├── tests/
│   └── test_checker.py
└── README.md
```

## Using your own data

Replace the files in `data/` with your own and run the same command. The format is straightforward.

**availability.csv**

| Column | Format | Example |
|---|---|---|
| `employee` | Full name | `Maria Lopez` |
| `day` | Day of week | `Monday` |
| `available_start` | 24h HH:MM | `08:00` |
| `available_end` | 24h HH:MM | `16:00` |
| `roles` | Comma-separated | `cashier,floor` |

**schedule.csv**

| Column | Format | Example |
|---|---|---|
| `employee` | Full name | `Maria Lopez` |
| `date` | YYYY-MM-DD | `2024-01-15` |
| `start_time` | 24h HH:MM | `09:00` |
| `end_time` | 24h HH:MM | `17:00` |
| `role` | Single role | `cashier` |

## Example output

```
ShiftGuard — Schedule Conflict Checker
========================================

Loaded 27 shifts for 6 employees.

--- Conflict Report ---

  Availability Conflicts
  ----------------------
    [!] Maria Lopez on 2024-01-20 (Saturday): scheduled 08:00-18:00 but only available 10:00-15:00

  Role Conflicts
  --------------
    [!] James Park on 2024-01-21: assigned role 'floor' but qualified for: barista, cashier

  Overlapping Shifts
  ------------------
    No issues found.

  Weekly Hour Limit
  -----------------
    [!] Maria Lopez is scheduled for 42.0 hours this week (limit: 40h)

  Daily Staffing
  --------------
    No issues found.

  Opening / Closing Coverage
  --------------------------
    [!] 2024-01-18 (Thursday): no opening coverage — no one starts at or before 08:00
    [!] 2024-01-20 (Saturday): no closing coverage — no one works until 19:00

========================================
Total issues found: 5
```

## Future improvements

- Export the report to a text or PDF file
- Simple web interface so managers can upload CSVs through a browser instead of the terminal
- Track hour preferences — flag employees who want at least X hours but aren't getting them
- Support multiple locations or departments
- Add manager notes per shift
- Option to check against labor law rules (minors, break requirements, etc.)
