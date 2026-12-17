# New Year's Resolution Tracker
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
#

from datetime import date, timedelta

from data import CHECKINS, GOALS, RAW_LOG, TODAY


# -------- Level 1 --------
# How many different days have a check in for this resolution.
def days_done(checkins, resolution):
    days = set()
    for day, habit in checkins:
        if habit == resolution:
            days.add(day)
    return len(days)


# -------- Level 2 --------
# (longest, current) streak of days in a row. A missed day breaks it.

def daily_streaks(checkins, resolution, today):
    days = set()
    for day, habit in checkins:
        if habit == resolution:
            days.add(date.fromisoformat(day))

    days = sorted(days)
    today = date.fromisoformat(today)

    longest = 0
    current = 0
    previous = None

    for day in days:
        if previous is not None and day == previous + timedelta(days=1):
            current += 1
        else:
            current = 1

        longest = max(longest, current)
        previous = day

    if previous != today and previous != today - timedelta(days=1):
        current = 0

    return longest, current


# -------- Level 3 --------
# Same as Level 2, with one freeze per calendar month.

def freeze_streaks(checkins, resolution, today):
    days = set()
    for day, habit in checkins:
        if habit == resolution:
            days.add(date.fromisoformat(day))

    if not days:
        return 0, 0

    today = date.fromisoformat(today)
    day = min(days)
    longest = 0
    current = 0
    used_freezes = set()

    while day <= today:
        month = (day.year, day.month)

        if day in days:
            current += 1
            longest = max(longest, current)
        elif day != today:
            if month not in used_freezes:
                used_freezes.add(month)
            else:
                current = 0

        day += timedelta(days=1)

    return longest, current



# -------- Level 4 --------
# (longest, current) streak of weeks in a row that met the goal.

def weekly_streaks(checkins, resolution, per_week, today):
    today = date.fromisoformat(today)
    days = set()

    for day, habit in checkins:
        if habit == resolution:
            checkin_day = date.fromisoformat(day)
            if checkin_day <= today:
                days.add(checkin_day)

    if not days:
        return 0, 0

    weeks = {}

    for day in days:
        monday = day - timedelta(days=day.weekday())
        weeks[monday] = weeks.get(monday, 0) + 1

    week = min(weeks)
    this_week = today - timedelta(days=today.weekday())
    longest = 0
    current = 0

    while week <= this_week:
        if weeks.get(week, 0) >= per_week:
            current += 1
            longest = max(longest, current)
        elif week != this_week:
            current = 0

        week += timedelta(days=7)

    return longest, current



# -------- Level 5 --------
# Turn the messy log into check ins. Returns (checkins, bad_lines).

def clean_log(lines, goals, today):
    import re

    checkins = []
    bad_lines = []
    today = date.fromisoformat(today)

    for number, line in enumerate(lines, start=1):
        parts = line.strip().lower().split(",")

        if len(parts) != 2:
            bad_lines.append(number)
            continue

        action = parts[0].strip()
        resolution = parts[1].strip()

        if resolution not in goals:
            bad_lines.append(number)
            continue

        if action == "undo":
            for i in range(len(checkins) - 1, -1, -1):
                if checkins[i][1] == resolution:
                    checkins.pop(i)
                    break
            else:
                bad_lines.append(number)
            continue

        try:
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", action):
                day = date.fromisoformat(action)
            elif re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", action):
                month, day_num, year = map(int, action.split("/"))
                day = date(year, month, day_num)
            else:
                raise ValueError

            if day > today:
                raise ValueError

            checkins.append((day.isoformat(), resolution))

        except ValueError:
            bad_lines.append(number)

    return checkins, bad_lines



# One row per resolution: (resolution, days, longest, current, unit).

def report(lines, goals, today):
    checkins, bad_lines = clean_log(lines, goals, today)
    rows = []

    for resolution, goal in goals.items():
        days = days_done(checkins, resolution)

        if goal == "daily":
            longest, current = freeze_streaks(
                checkins, resolution, today
            )
            unit = "days"
        else:
            longest, current = weekly_streaks(
                checkins, resolution, goal, today
            )
            unit = "weeks"

        rows.append((resolution, days, longest, current, unit))

    rows.sort(key=lambda row: (-row[1], row[0]))

    return rows



if __name__ == "__main__":
    # Try your functions here.
    print(days_done(CHECKINS, "read"))
