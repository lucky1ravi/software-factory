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

## Questions
1. Is location typed freely or picked from a list? (suggested: typed freely; the filter offers the locations already used, ignoring capitals and surrounding spaces)
2. Which status changes are allowed? (suggested: any status to any other, so a cancelled or filled position can be reopened; date opened stays as it was)
3. How do the filters and list work? (suggested: one status, one skill and one location at a time, combined; all statuses shown at first; newest date opened first)
4. What does the CSV hold? (suggested: the positions matching the current filters, with code name, title, skills, location, status and date opened)
5. May two positions have the same code name, even with the same title? (suggested: yes, since one project can have several seats)
6. Where are skills kept up? (suggested: a Skills screen lists them, where all three roles add and the admin renames; recruiters and admins can also add one while filling in a position)
7. Two people edit the same position at once. What happens? (suggested: the second save is refused, says someone else changed it, and shows how to load the new values)
8. What limits apply? (suggested: code name 60 characters, title 100, location 100, skill name 50, 1 to 10 skills per position, 50 positions per page)
9. How does date opened work? (suggested: "today" is the date in India; any past date is allowed; it can be corrected when editing)
