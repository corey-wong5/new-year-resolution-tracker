# New Year's Resolution Tracker
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
#
import calendar
from datetime import date, timedelta

from data import CHECKINS, GOALS, RAW_LOG, TODAY


# -------- Level 1 --------
# How many different days have a check in for this resolution.
def days_done(checkins, resolution):
    days = set()
    for day, r in checkins:
        if r == resolution:
            days.add(day)
    return len(days)


# -------- Level 2 --------
# (longest, current) streak of days in a row. A missed day breaks it.
def daily_streaks(checkins, resolution, today):
    #collecting unique dates
    days = set()
    for day, r in checkins:
        if r == resolution:
            days.add(date.fromisoformat(day))
    if not days:
        return(0,0)
    
    #longest streak
    ordered = sorted(days)
    longest = 1
    run = 1
    for i in range(1, len(ordered)):
        #checks if the dates are consecutive
        #current date - one before it = 1 day, so the dates are consecutive
        if ordered[i] - ordered [i-1] == timedelta(days=1):
           #increases the streak by 1
            run += 1
        else:
            #streak stays at 1
            run = 1
        #finds longest streak - larger of the values
        longest = max(longest, run)
    
    #current streak

    #converts today's string to a date
    d = date.fromisoformat(today)
    if d not in days:
        #a missing check in today won't break the streak
        d -= timedelta(days=1)
    current = 0
    while d in days:
        current += 1
        d -= timedelta(days=1)
    
    return(longest, current)


# -------- Level 3 --------
# Same as Level 2, with one freeze per calendar month.
def freeze_streaks(checkins, resolution, today):
    days = set()
    for day, r in checkins:
        if r == resolution:
            days.add(date.fromisoformat(day))
    if not days:
        return(0,0)

    end = date.fromisoformat(today)
    #finds earliest day in the set
    d = min(days)
    streak = 0
    longest = 0
    used = set()

    while d <= end:
        if d in days:
            streak += 1
            longest = max(longest, streak)
        elif d != end:
            month = (d.year, d.month)
            if month not in used:
                used.add(month)
            else:
                streak = 0
        d += timedelta(days=1)

    return(longest, streak) 


# -------- Level 4 --------
# (longest, current) streak of weeks in a row that met the goal.
def weekly_streaks(checkins, resolution, per_week, today):
    days = set()
    for day, r in checkins:
        if r == resolution:
            days.add(date.fromisoformat(day))
    if not days:
        return(0,0)
    #create empty dictionary for counts
    counts = {}
    for d in days:
        #returns 0 for monday up to a 6 for sunday
        #monday helps to identify the week so every day... 
        #in the week produces the same key
        monday = d - timedelta(days=d.weekday())
        #looks up the current count of weeks, and gives 0 if week isn't added yet
        counts[monday] = counts.get(monday, 0) + 1

    #convert today to a date and move it back to its MOnday
    this_week = date.fromisoformat(today)
    this_week -= timedelta(days=this_week.weekday())
    w = min(counts)
    streak = 0
    longest = 0

    while w <= this_week:
        #gives the week's day count, asks whether goal is met
        if counts.get(w, 0) >= per_week:
            #add 1 to streak if goal is met
            streak += 1
            longest = max(longest, streak)
        elif w != this_week:
            #breaks streak on a missed week, if it's not current week
            streak = 0
        w += timedelta(days=7) 
    return(longest, streak)
    


# -------- Level 5 --------
# Turn the messy log into check ins. Returns (checkins, bad_lines).

#cleans up the entries to help read dates specifically
def clean_dates(text):
    try:
        #separates the text if it is split by "-"
        if "-" in text:
            y, m, d = text.split("-")
        #separates the text if it is split by "/"
        elif "/" in text:
            m, d, y = text.split("/")
        else:
            return None
        #year has to have 4 digits
        if len(y) != 4:
            return None
        #builds the real date
        return date(int(y), int(m), int(d))
    #catches errors/invalid dates so it doesn't crash
    except ValueError:
        return None


def clean_log(lines, goals, today):
    end = date.fromisoformat(today)
    checkins = []
    bad = []
    #gives each line with its number
    for n, line in enumerate(lines, start = 1):
        #handles capital letters, shoulg give exactly 2 pieces
        parts = line.lower().split(",")
        if len(parts) != 2:
            #records the line number and continues so program goes
            bad.append(n)
            continue
        first = parts[0].strip()
        name = parts[1].strip()
        #flags unknown resolutions
        if name not in goals:
            bad.append(n)
            continue
        #removes a checkin
        if first == "undo":
            for i in range(len(checkins) -1, -1, -1):
                if checkins[i][1] == name:
                    del checkins[i]
                    break
            else:
                bad.append(n)
            continue
        d = clean_dates(first)
        #flags if no date or if it's in the future
        if d is None or d > end:
            bad.append(n)
            continue
        #turns date back into iso format
        checkins.append((d.isoformat(), name))
    return checkins, bad



# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    checkins, bad = clean_log(lines, goals, today)
    rows = []
    #gives each key and value from dictionary
    for name, goal in goals.items():
        days = days_done(checkins, name)
        #checks if goal is a number, and whether it's daily or weekly
        if isinstance(goal, int):
            longest, current = weekly_streaks(checkins, name, goal, today)
            unit = "weeks"
        else: 
            longest, current =  freeze_streaks(checkins, name, today)
            unit = "days"
        rows.append((name, days, longest, current, unit))
    #sorts the list in place, sorts days most to fewest
    rows.sort(key=lambda row: (-row[1], row[0]))
    return rows

#added calendar view
def month_view(checkins, resolution, today, year, month):
    days = {date.fromisoformat(d) for d, r in checkins if r == resolution}
    end = date.fromisoformat(today)

    status = {}
    used = set()
    if days:
        d = min(days)
        while d <= end:
            if d in days:
                status[d] = "X"
            elif d != end:
                m = (d.year, d.month)
                if m not in used:
                    used.add(m)
                    status[d] = "_"
                else:
                    status[d] = "-"
            d += timedelta(days=1)

    print(f"{resolution} - {calendar.month_name[month]} {year}")
    print("".join(f"{n:<5}" for n in ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]))
    for week in calendar.monthcalendar(year, month):
        row = ""
        for day in week:
            if day == 0:
                row += "     "
            else:
                row += f"{day:>2}{status.get(date(year, month, day), '.')}  "
        print(row)
    print("KEY: |X = Check-In | _ = Freeze | - = Missed | . = Not Tracked|")  

def friendly_report(lines, goals, today):
    print("GOAL UPDATES: ")
    rows = report(lines, goals, today)
    for name, days, longest, current, unit in rows:
        print(f"{name}: {days} {plural(days, 'days')} done, "
              f"longest streak {longest} {plural(longest, unit)}, "
              f"current streak {current} {plural(current, unit)}")

#fixes the singular ones. ex. "1 days" - shouldn't be plural
def plural(number, unit):
    if number == 1:
        return unit.rstrip("s")
    return unit


if __name__ == "__main__":
    # Try your functions here.
    print(CHECKINS[:5])
    print(GOALS)
    print(TODAY)
    print(RAW_LOG[:5])
    #month view check
    month_view(CHECKINS, "read", TODAY, 2027, 1)
    #friendly report check
    friendly_report(RAW_LOG, GOALS, TODAY)
