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
def clean_log(lines, goals, today):
    return None


# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    return None


if __name__ == "__main__":
    # Try your functions here.
    print(CHECKINS[:5])
    print(GOALS)
    print(TODAY)
    print(RAW_LOG[:5])
