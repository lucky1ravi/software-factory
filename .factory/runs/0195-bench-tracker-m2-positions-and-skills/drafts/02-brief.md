# Bench Tracker M2: positions and skills

## Goal
Recruiters keep the open positions and delivery managers look at them, in Bench Tracker. Positions use one shared skills list that bench people will use later.

## What we know
- A position is one seat: project code name, title, required skills, location, status (open, on hold, filled, cancelled) and date opened.
- Code name, title, at least one skill, location and status are required.
- Date opened is today unless changed, never in the future.
- People list positions, filter by status, skill and location, open one, and download the list as CSV.
- Recruiters and admins add and edit positions; delivery managers only view.
- Recruiters, delivery managers and admins add skills; only the admin renames one.
- Two skills may not differ only in capitals or surrounding spaces.
- Nothing is deleted. A cancelled position can be reopened.
- Every change goes into the change log. CSV formula cells are made harmless. All data is made up.
- The app already has sign-in, roles, a change log and CSV download.

## Decisions
1. Location is typed freely. The filter offers the locations already used, ignoring capitals and surrounding spaces.
2. Any status can change to any other. Reopening keeps the date opened.
3. Filters take one status, one skill and one location, combined. All statuses show at first, newest date opened first.
4. The CSV holds the positions matching the current filters: code name, title, skills, location, status, date opened.
5. Two positions may have the same code name and title.
6. A Skills screen lists all skills; all three roles add there and the admin renames. Recruiters and admins can also add one while filling in a position.
7. When two people edit one position, the second save is refused and that person loads the new values.
8. Limits: code name 60 characters, title 100, location 100, skill name 50, 1 to 10 skills per position, 50 positions per page.
9. "Today" is the date in India. Any past date is allowed and can be corrected when editing.
