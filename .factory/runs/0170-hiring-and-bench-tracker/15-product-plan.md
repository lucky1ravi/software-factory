# Product plan: Bench Tracker

## Goal
One place where a made-up services company (about 30 staff, all data made up) sees open positions, candidates and the people between projects, and checks its own bench before hiring from outside. New web app with sign-in and a database.

## Who uses it
- **Recruiter:** keeps positions, candidates and interview feedback.
- **Delivery manager:** keeps the bench.
- **Admin:** manages user accounts and reads the change record.

Employees on the bench and candidates don't sign in.

## Releases
| Release | Module | What a person can do then |
|---|---|---|
| 1 | M1 Sign-in, users and change record | Sign in; admin manages accounts and sees who changed what |
| 1 | M2 Positions | Keep open positions and their skills, download them |
| 1 | M3 Candidates | Move candidates through the stages, download them |
| 1 | M4 Bench | Keep the bench, see who is free when, download it |
| 2 | M5 Interview feedback | Write and read feedback on a candidate |
| 2 | M6 Bench suggestions | See which bench people fit a position |
| 2 | M7 Dashboard | See position age, days on bench, candidates by stage |

## Terms
- **User:** a staff member who can sign in. Has one role.
- **Position:** a job to be filled, known by its project code name. Status: open, on hold, filled, cancelled.
- **Candidate:** a person from outside who is considered for a position.
- **Stage:** applied, screened, interview, offer, joined, rejected.
- **Feedback:** a note on one interview of a candidate.
- **Bench person:** an employee between projects, or about to be. Not the same as a user.
- **Free date:** the day a bench person is free for a new project.
- **Days on bench:** today minus the free date; 0 if that date is still ahead.
- **Position age:** days since the date opened, until filled or cancelled.
- **Skill:** an entry from one shared list, used by positions, candidates and bench people.
- **Change record:** the list of who changed what, and when.
- **Archive:** hide a record from lists without deleting it.

## Data
| Data | Main fields | Kept by | Built in |
|---|---|---|---|
| User | name, work email, password (hashed), role, active | Admin | M1 |
| Change record | who, when, record, action, old and new value | The app; nobody edits it | M1 |
| Skill | name | Recruiter, delivery manager, admin | M2 |
| Position | project code name, skills, location, status, date opened, date filled or cancelled | Recruiter | M2 |
| Candidate | name, email, skills, position, stage, date of last stage change | Recruiter | M3 |
| Bench person | name, work email, skills, free date, on bench or left (with date) | Delivery manager | M4 |
| Feedback | candidate, interview date, author, result, notes | Its author | M5 |

Nothing about health, salary or identity numbers is kept.

## Roles and rights
| What | Recruiter | Delivery manager | Admin |
|---|---|---|---|
| Positions | edit | view | edit |
| Candidates | edit | view | edit |
| Feedback | view, add, edit own | view, add, edit own | view, add, edit own |
| Bench | view | edit | edit |
| Skill list | view, add | view, add | view, add, rename |
| Dashboard, suggestions, CSV | yes | yes | yes |
| History of one record | yes | yes | yes |
| Whole change record, user accounts | no | no | yes |

## Decisions
1. One company, one shared set of data. The request names one company.
2. Sign-in and the change record come first, so every later module records its changes the same way.
3. Nothing is deleted and there is no bulk change. Records are archived after a confirmation and can be restored by whoever may edit them.
4. Accounts are made by the admin, who sets a temporary password. No email is sent, so no mail service is needed.
5. A candidate belongs to one position at a time and has one stage.
6. One skill list for everybody, so that matching compares like with like.
7. CSV download is part of each list's module. It follows the filters on screen and can't run formulas in a spreadsheet.
8. Suggestions only advise; they never block hiring.
9. Days on bench count from the free date, so no second date is needed.

## Left out
- Import of data from files or other systems
- Email and calendar messages, interview scheduling
- CV or other file uploads
- Sign-in through a company account
- A careers page or any access for candidates or bench employees
- Projects, staffing plans, booking a bench person onto a position
- Salary, health or identity data
- Erasing or expiring personal data. This is acceptable only because all data is made up; real people's data would need it first.

## Open questions
None stops the work. The suggested answer is what the plan does now.
1. May delivery managers see candidates and add interview feedback? Suggested: yes.
2. Can one person be a candidate for several positions at once? Suggested: no. Changing this after M3 means reworking candidate data.
3. Should suggestions also compare location? Suggested: no, bench people have no location in the request.
4. How far ahead may a free date be for a person to be suggested? Suggested: 30 days.
5. No industry duties file, code map or list of standard tools came with this run. Suggested: go on without; the builder chooses the tools in M1.
