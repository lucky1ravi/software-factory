# Bench Tracker M2: positions and skills

### What do you want?

Add positions to the web app "Bench Tracker". It already has sign-in with the roles recruiter, delivery manager and admin, a change log, and reusable CSV download.

Who needs it: recruiters keep the open positions; delivery managers look at them.

What must happen:
- A position is one seat to be filled: project code name, title, required skills, location, status (open, on hold, filled, cancelled) and date opened.
- List positions, filter by status, skill and location, open one, add and edit.
- Skills come from one shared list, which bench people will use later. Recruiters, delivery managers and admins can add a skill; only the admin renames one.
- Download the position list as CSV.

Rules:
- Recruiters and admins add and edit positions; delivery managers only view.
- A position needs a code name, title, at least one skill, location and status.
- Date opened is today unless changed, and never in the future.
- Two skills may not differ only in capitals or surrounding spaces.
- Positions and skills are never deleted; a position is cancelled and can be reopened.
- Every change goes into the change log. CSV cells that a spreadsheet would run as a formula are made harmless. All data is made up.

### Which app is it about?

Bench Tracker

### When do you need it?

_No response_
