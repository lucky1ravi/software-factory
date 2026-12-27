# Bench Tracker M3: candidates and feedback

### What do you want?

Add candidates to the web app "Bench Tracker". It already has sign-in with the roles
recruiter, delivery manager and admin, a change log, CSV download, and positions
(one seat each, with a project code name and status).

Who needs it: recruiters move candidates through hiring; recruiters and delivery
managers record interview feedback.

What must happen:
- A candidate has a made-up name, work email, one position and a stage: applied,
  screened, interview, offer, joined or rejected.
- Add and edit candidates, list and filter them by position and stage, see them on
  their position, and change the stage.
- Interview feedback on a candidate: author, date, recommendation (yes, unsure, no)
  and a note. A candidate can have several.
- Download the candidate list as CSV, without feedback notes.

Rules:
- Recruiters and admins add and edit candidates and stages. Delivery managers view
  them. All three roles read and add feedback; only its author edits it.
- A new candidate starts at applied. The recruiter may move to any stage, also back,
  to correct mistakes or reopen a rejected candidate.
- A new candidate can only be added to an open position.
- When a candidate is set to joined, ask whether to mark the position filled.
- A person considered for two positions is added once for each.
- Candidates and feedback are never deleted.
- The note field reminds users: nothing about health, salary or identity numbers.
  There are no fields for these.
- Every change goes into the change log. CSV cells that a spreadsheet would run as
  a formula are made harmless. All data is made up.

### Which app is it about?

Bench Tracker

### When do you need it?

_No response_
