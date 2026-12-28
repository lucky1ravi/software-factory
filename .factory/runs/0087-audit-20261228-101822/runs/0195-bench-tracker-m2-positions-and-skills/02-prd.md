# Bench Tracker M2: positions and skills

## Goal
Recruiters keep the open positions and delivery managers look at them, in Bench Tracker. Positions use one shared skills list that bench people will use later.

## Users
- Recruiter: adds, edits, views and downloads positions; views and adds skills.
- Delivery manager: views and downloads positions; views and adds skills.
- Admin: adds, edits, views and downloads positions; views, adds and renames skills; reads the change log.

## Requirements

### REQ-1: Add a position
A recruiter or admin can add a position, which is one seat to be filled, with project code name, title, required skills, location, status and date opened. Code name, title, at least one skill, location and status are required. Status is one of open, on hold, filled or cancelled.
- Source: 00-request.md, "A position is one seat to be filled: project code name, title, required skills, location, status (open, on hold, filled, cancelled) and date opened."
- Source: 00-request.md, "A position needs a code name, title, at least one skill, location and status."
- Source: 00-request.md, "Recruiters and admins add and edit positions; delivery managers only view."
- Source: 00-answers.md, "May two positions have the same code name, even with the same title? One project can have several seats. (suggested: Yes)"
- Source: 00-answers.md, "(suggested: Code name 60 characters, title 100, location 100, skill name 50, 1 to 10 skills per position, 50 positions per page.)"
- Source: 00-answers.md, "(suggested: Typed freely)"
- Suggested: spaces at the start and end of code name, title and location are removed, and a field with only spaces counts as empty
- Suggested: status is preset to open on a new position
- Suggested: one skill is on a position only once
- Suggested: after saving, the person sees the saved position
- Screen: yes
- REQ-1.a: Given a signed-in recruiter or admin, when they save a position with a code name, title, 1 skill, location and status, then it is saved and they see it with those values.
- REQ-1.b: Given a position form with the code name, title, skills or location empty or only spaces, when it is saved, then nothing is saved, the form says which field is missing, and what was typed stays.
- REQ-1.c: Given a position form with a code name of 61 characters, a title of 101, a location of 101 or 11 skills, when it is saved, then nothing is saved and the form says which limit was passed.
- REQ-1.d: Given a position with code name "Falcon" and title "Java developer" exists, when a recruiter adds another with the same code name and title, then both are kept as separate positions.
- REQ-1.e: Given a delivery manager, when they try to add a position on screen or by a direct call to the server, then no add action is offered, the page or server refuses, and nothing is saved.
- REQ-1.f: Given a filled-in form, when the recruiter presses Save 2 times within 1 second, then only one position is added.
- REQ-1.g: Given no connection, when a recruiter saves a new position, then the form says the save failed, keeps what was typed, and does not send it later by itself.

### REQ-2: Date opened
The date opened of a new position is today in India unless the person changes it. It is never in the future. Any past date is allowed.
- Source: 00-request.md, "Date opened is today unless changed, and never in the future."
- Source: 00-answers.md, "is the date in India; any past date is allowed; it can be corrected when editing."
- Suggested: a position is not saved with an empty date opened
- Screen: yes
- REQ-2.a: Given it is 27 December in India, even if the date on the person's device is still 26 December, when a recruiter opens the form for a new position, then date opened shows 27 December.
- REQ-2.b: Given a new or existing position, when a recruiter saves it with tomorrow's date in India, then nothing is saved and the form says the date can't be in the future.
- REQ-2.c: Given a new position, when a recruiter saves it with a date one year ago, then it is saved with that date.
- REQ-2.d: Given the date opened field is empty, when the position is saved, then nothing is saved and the form asks for a date.

### REQ-3: Edit a position
A recruiter or admin can edit every field of a position, including the date opened. The rules and limits of REQ-1 and REQ-2 apply.
- Source: 00-request.md, "Recruiters and admins add and edit positions; delivery managers only view."
- Source: 00-answers.md, "it can be corrected when editing."
- Screen: yes
- REQ-3.a: Given an existing position, when a recruiter changes its title and date opened and saves, then the position shows the new title and date.
- REQ-3.b: Given an existing position, when a recruiter removes all its skills or empties its location and saves, then nothing changes and the form says what is missing.
- REQ-3.c: Given a delivery manager, when they try to edit a position on screen or by a direct call to the server, then no edit action is offered, the page or server refuses, and the position is unchanged.
- REQ-3.d: Given no connection, when a recruiter saves an edit, then the form says the save failed, keeps what was typed, and the position is unchanged.

### REQ-4: Change the status
A recruiter or admin can change a position from any status to any other when editing it, so a cancelled position can be reopened. The date opened stays as it was.
- Source: 00-request.md, "Positions and skills are never deleted; a position is cancelled and can be reopened."
- Source: 00-answers.md, "Reopening keeps the original date opened. (suggested: Any status to any other)"
- Screen: yes
- REQ-4.a: Given an open position, when a recruiter sets it to cancelled and saves, then it shows cancelled and is still in the list.
- REQ-4.b: Given a cancelled position opened on 1 November, when a recruiter sets it to open and saves, then it shows open with date opened 1 November.
- REQ-4.c: Given a filled position, when an admin sets it to on hold and saves, then it shows on hold.
- REQ-4.d: Given a delivery manager, when they send a status change to the server, then it is refused and the status is unchanged.

### REQ-5: Two people editing one position
When a position has been saved by someone else after a person started editing it, that person's save is refused and they can load the new values.
- Source: 00-answers.md, "(suggested: The second save is refused and the person loads the new values)"
- Suggested: renaming a skill does not count as a change to the positions that have it
- Screen: yes
- REQ-5.a: Given two recruiters editing the same position and the first has saved, when the second saves, then nothing changes, the page says someone else changed the position, and it offers to load the new values.
- REQ-5.b: Given a refused save, when the person loads the new values, then the form shows the first person's values, and a new save with their own change succeeds.
- REQ-5.c: Given a recruiter is editing a position and an admin renames one of its skills, when the recruiter saves, then the save succeeds and the position shows the new skill name.

### REQ-6: List positions
Recruiters, delivery managers and admins can see a list of positions. At first it shows all statuses, newest date opened first, 50 positions per page.
- Source: 00-request.md, "List positions, filter by status, skill and location, open one, add and edit."
- Source: 00-request.md, "Recruiters keep the open positions; delivery managers look at them."
- Source: 00-answers.md, "all statuses shown at first; newest date opened first."
- Source: 00-answers.md, "50 positions per page."
- Suggested: each entry in the list shows code name, title, skills, location, status and date opened
- Suggested: positions with the same date opened are listed with the one added last first
- Suggested: all three roles reach the list by a "Positions" link on the home page and in the top bar
- Suggested: the list works on screens 360 px and wider without sideways scrolling, and long values wrap
- Suggested: the old "Member" role has no access to positions or skills
- Screen: yes
- REQ-6.a: Given 60 positions, when a delivery manager opens the list, then they see the 50 with the newest date opened and can go to a second page with the other 10.
- REQ-6.b: Given no positions, when a user opens the list, then the page says there are no positions yet.
- REQ-6.c: Given no connection, when a user opens the list, then the page says it could not load.
- REQ-6.d: Given a person who is not signed in, or a user with only the Member role, when they ask the server for positions, then it is refused.
- REQ-6.e: Given positions of another company, when a user opens the list, then none of them are shown.
- REQ-6.f: Given a 360 px wide screen and a position with a 60-character code name, a 100-character title and location and 10 skills, when the list is shown, then every value is readable and the page does not scroll sideways.

### REQ-7: Filter by status
A user can filter the list by one status. It combines with the skill and location filters.
- Source: 00-request.md, "filter by status, skill and location"
- Source: 00-answers.md, "(suggested: One status, one skill and one location at a time, combined;"
- Suggested: changing any filter goes back to the first page
- Screen: yes
- REQ-7.a: Given open and cancelled positions, when a user picks "open", then only open positions are listed.
- REQ-7.b: Given a status filter and no position with that status, when it is applied, then the page says no positions match.
- REQ-7.c: Given a user on page 2 of the list, when they pick a status, then they see page 1 of the matching positions.
- REQ-7.d: Given a status filter is set, when the user sets it back to all statuses, then positions of every status are listed again.

### REQ-8: Filter by skill
A user can filter the list by one skill. It combines with the status and location filters.
- Source: 00-request.md, "filter by status, skill and location"
- Source: 00-answers.md, "(suggested: One status, one skill and one location at a time, combined;"
- Suggested: the skill filter offers every skill in the list of skills
- Screen: yes
- REQ-8.a: Given a position with skills "Java" and "AWS", when a user picks "AWS", then that position is listed and positions without "AWS" are not.
- REQ-8.b: Given a skill that no position has, when a user picks it, then the page says no positions match.
- REQ-8.c: Given status "open" and skill "Java" are picked, when the list is shown, then only positions that are open and have "Java" are listed.

### REQ-9: Filter by location
A user can filter the list by one location, picked from the locations that positions already have, ignoring capitals and surrounding spaces. It combines with the status and skill filters.
- Source: 00-request.md, "filter by status, skill and location"
- Source: 00-answers.md, "With free typing, the filter offers the locations already used, ignoring capitals and surrounding spaces."
- Suggested: a location written in 2 or more ways is offered once, spelled as on the position added first among those that have it
- Screen: yes
- REQ-9.a: Given positions with locations "Pune", "pune" and " PUNE ", when a user opens the location filter, then the location is offered once, and picking it lists all three.
- REQ-9.b: Given no positions, when a user opens the location filter, then it offers no locations.
- REQ-9.c: Given status "open", skill "Java" and location "Pune" are picked, when the list is shown, then only positions that match all three are listed.

### REQ-10: Open one position
Recruiters, delivery managers and admins can open a position and see its code name, title, skills, location, status and date opened.
- Source: 00-request.md, "List positions, filter by status, skill and location, open one, add and edit."
- Source: 00-request.md, "delivery managers only view."
- Screen: yes
- REQ-10.a: Given a position in the list, when a delivery manager opens it, then they see all six values and no edit action.
- REQ-10.b: Given an address of a position that does not exist or belongs to another company, when a user opens it, then the page says the position was not found and shows no data.
- REQ-10.c: Given no connection, when a user opens a position, then the page says it could not load.

### REQ-11: Download positions as CSV
Recruiters, delivery managers and admins can download as CSV the positions that match the current filters, with code name, title, skills, location, status and date opened. Cells that a spreadsheet would run as a formula are made harmless.
- Source: 00-request.md, "Download the position list as CSV."
- Source: 00-request.md, "CSV cells that a spreadsheet would run as a formula are made harmless."
- Source: 00-answers.md, "Columns would be code name, title, skills, location, status and date opened. (suggested: The positions matching the current filters)"
- Suggested: everyone who can view the position list, including delivery managers, can download it
- Suggested: the file holds all matching positions from every page, in the order of the list
- Suggested: the skills of one position are in one cell, separated by "; "
- Screen: yes
- REQ-11.a: Given 60 open positions and 5 cancelled, when a delivery manager filters on "open" and downloads, then the file has a header row and the 60 open positions with the six columns.
- REQ-11.b: Given a position with the title "=1+1", when the list is downloaded, then the title cell starts with an apostrophe and a spreadsheet does not calculate it.
- REQ-11.c: Given filters that match nothing, when a user downloads, then the file has only the header row.
- REQ-11.d: Given no connection, when a user downloads, then the page says the download failed.
- REQ-11.e: Given a person who is not signed in, when they request the file from the server, then it is refused.

### REQ-12: Skills screen
Recruiters, delivery managers and admins can see all skills of the one shared list on a Skills screen.
- Source: 00-request.md, "Skills come from one shared list, which bench people will use later."
- Source: 00-answers.md, "(suggested: A Skills screen lists all skills, where all three roles add and the admin renames;"
- Suggested: skills are ordered by name, ignoring capitals
- Suggested: all three roles reach the screen by a "Skills" link on the home page and in the top bar
- Suggested: the screen works on screens 360 px and wider without sideways scrolling, and long names wrap
- Screen: yes
- REQ-12.a: Given skills "java", "AWS" and "React", when a delivery manager opens the screen, then they are listed as AWS, java, React.
- REQ-12.b: Given no skills, when a user opens the screen, then it says there are no skills yet.
- REQ-12.c: Given no connection, when a user opens the screen, then it says it could not load.
- REQ-12.d: Given a person who is not signed in, when they ask the server for skills, then it is refused.

### REQ-13: Add a skill on the Skills screen
Recruiters, delivery managers and admins can add a skill. A skill may not differ from an existing one only in capitals or surrounding spaces.
- Source: 00-request.md, "Recruiters, delivery managers and admins can add a skill; only the admin renames one."
- Source: 00-request.md, "Two skills may not differ only in capitals or surrounding spaces."
- Source: 00-answers.md, "skill name 50"
- Suggested: spaces at the start and end of a skill name are removed, and an empty name is refused
- Screen: yes
- REQ-13.a: Given no skill named "Java", when a delivery manager adds "Java", then it appears on the Skills screen and can be picked on a position.
- REQ-13.b: Given a skill "Java", when a user adds " java ", then nothing is added and the page says the skill already exists.
- REQ-13.c: Given the add field is empty, only spaces or 51 characters long, when the user saves, then nothing is added and the page says why.
- REQ-13.d: Given two users add "Kotlin" at the same moment, when both saves arrive, then one skill is added and the other user is told it already exists.
- REQ-13.e: Given no connection, when a user adds a skill, then the page says the save failed and keeps the typed name.

### REQ-14: Add a skill while filling in a position
A recruiter or admin can add a skill to the shared list while filling in a position. The rules of REQ-13 apply.
- Source: 00-answers.md, "recruiters and admins can also add one while filling in a position."
- Suggested: the new skill is saved to the shared list at once, selected on the position, and stays in the list even if the position is not saved
- Screen: yes
- REQ-14.a: Given a half-filled position form, when a recruiter adds the new skill "Terraform", then it is selected on the form and what was typed stays.
- REQ-14.b: Given a skill "Java", when a recruiter tries to add "JAVA" on the form, then no second skill is made and the form says it already exists.
- REQ-14.c: Given a recruiter added a skill on the form, when they leave without saving the position, then the skill is still on the Skills screen.

### REQ-15: Rename a skill
Only the admin can rename a skill. Positions that have it show the new name. The new name may not differ from another skill only in capitals or surrounding spaces.
- Source: 00-request.md, "only the admin renames one."
- Source: 00-request.md, "Two skills may not differ only in capitals or surrounding spaces."
- Suggested: the admin may change only the capitals of a skill's own name
- Suggested: if the skill was renamed by someone else after the admin started, the save is refused and the admin loads the new name
- Screen: yes
- REQ-15.a: Given a skill "Javascript" on 3 positions, when the admin renames it to "JavaScript", then the Skills screen and all 3 positions show "JavaScript".
- REQ-15.b: Given skills "Java" and "Kotlin", when the admin renames "Kotlin" to " JAVA ", then nothing changes and the page says the skill already exists.
- REQ-15.c: Given a recruiter or delivery manager, when they try to rename a skill on screen or by a direct call to the server, then no rename action is offered and the server refuses.
- REQ-15.d: Given the new name is empty or 51 characters long, when the admin saves, then nothing changes and the page says why.
- REQ-15.e: Given two admins renaming the same skill and the first has saved, when the second saves, then it is refused and they can load the new name.

### REQ-16: No deleting
Positions and skills are never deleted.
- Source: 00-request.md, "Positions and skills are never deleted; a position is cancelled and can be reopened."
- Screen: yes
- REQ-16.a: Given any user, including the admin, when they view a position or the Skills screen, then no delete action is offered.
- REQ-16.b: Given an existing position or skill, when a user sends a delete call to the server, then it is refused and the record stays.

### REQ-17: Changes to positions in the change log
Every added position and every changed field of a position is recorded in the change log with who, what, old value, new value and time (P6).
- Source: 00-request.md, "Every change goes into the change log."
- Suggested: the admin's "kind of record" filter offers "Position"
- Suggested: the change log names a position by its code name and title, so positions with both the same look alike there
- Screen: yes
- REQ-17.a: Given a recruiter changes the status of the position with code name "Falcon" and title "Java developer" from open to cancelled, when the admin opens the change log, then there is an entry with the recruiter, "Falcon" and "Java developer" naming the position, the field, "open", "cancelled" and the time.
- REQ-17.b: Given a recruiter adds a position, when the admin filters the change log on "Position", then the entries show the values it was added with.
- REQ-17.c: Given a save that is refused or changes nothing, when the admin opens the change log, then there is no new entry.
- REQ-17.d: Given the change log entry cannot be written, when a position is saved, then the position is not changed and the person is told the save failed.

### REQ-18: Changes to skills in the change log
Every added and every renamed skill is recorded in the change log (P6).
- Source: 00-request.md, "Every change goes into the change log."
- Suggested: the admin's "kind of record" filter offers "Skill"
- Suggested: a rename makes one entry for the skill and none for the positions that have it
- Screen: yes
- REQ-18.a: Given a delivery manager adds a skill, when the admin filters the change log on "Skill", then there is an entry with the delivery manager, the skill name and the time.
- REQ-18.b: Given the admin renames a skill that 3 positions have, when they open the change log, then there is one entry with the old and the new name.
- REQ-18.c: Given a skill add or rename that is refused, when the admin opens the change log, then there is no entry for it.

## Must stay the same
- Sign-in, the authenticator step, sessions and roles work as before.
- User management and the change log stay for admins only, enforced on the server.
- Existing change log entries, its "User" filter and its other filters, and its CSV download keep working.
- The user list CSV download keeps its columns and contents.
- A company never sees another company's data. This covers positions, skills and their change log entries.
- A change that cannot be logged is not made, and change log entries cannot be edited or deleted.
- All data, including tests and examples, is made up (P10).

## Out of scope
- Bench people and their use of the skills list: a later module (M4).
- Candidates and interview feedback (M3), bench matches (M5) and the dashboard (M6).
- Deleting positions or skills, and merging skills.
- Bulk edit and import.
- Email or other notices about new or changed positions.
- A list of locations kept by the admin: location is typed freely.
- Searching positions by text, and picking more than one status, skill or location in a filter.
- A delivery date: the request gives none.

## Later
- Keep the chosen filters in the page address, so a filtered list can be shared by its link.
- Suggest locations already used while typing one on a position, to get fewer spellings.

## Changes
- REQ-1.f: the double press of Save now has a number: 2 times within 1 second.
- REQ-9: the rule on spellings of one location now says "2 or more ways".
- REQ-11: removed the source line naming product-plan.md. Who may download is now a "Suggested" line; the rule itself is unchanged and agrees with the product plan.
- REQ-17: added a "Suggested" line that the change log names a position by code name and title; REQ-17.a now uses it.
