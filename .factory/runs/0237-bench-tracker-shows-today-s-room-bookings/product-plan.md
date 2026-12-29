# App: Bench Tracker

# Bench Tracker: product plan

## Goal
One web app where about 30 staff of one made-up company see open positions, candidates and employees between projects, and check the bench before hiring from outside. It is a new app. All data in it is made up.

## Who uses it
- **Recruiter:** keeps positions and candidates, records interview feedback.
- **Delivery manager:** keeps the bench, looks at positions, gives interview feedback.
- **Admin:** manages users and reads the change log.

Candidates and bench people do not sign in.

## Releases
| Release | Module | What a person can do then |
|---|---|---|
| 1 | M1 Sign-in, users and change log | Sign in; admin manages users and sees who changed what |
| 1 | M2 Positions and skills | Keep positions and download them |
| 1 | M3 Candidates and feedback | Move candidates through stages and record feedback |
| 1 | M4 Bench | Keep the bench with skills and free dates |
| 2 | M5 Bench matches | See which bench people fit a position |
| 2 | M6 Dashboard | See position age, days on the bench and candidates by stage |

## Terms
- **User:** a person who can sign in.
- **Position:** one seat to be filled, under a project code name.
- **Position status:** open, on hold, filled or cancelled.
- **Candidate:** a person being considered for one position.
- **Stage:** applied, screened, interview, offer, joined or rejected.
- **Interview feedback:** one user's note and recommendation on a candidate.
- **Bench person:** an employee between projects. Not a user by that fact.
- **Bench:** the bench people whose record is "on bench".
- **Free date:** the day a bench person is, or was, free for a new project.
- **Skill:** an entry in one shared list, used by positions and bench people.
- **Match:** a bench person suggested for a position.
- **Change log:** the record of who changed what and when.

## Data
| Data | Holds | Kept by | Module |
|---|---|---|---|
| User | name, work email, password (stored hashed), role, active | Admin | M1 |
| Change log entry | who, what record, old and new value, when | The app; nobody edits it | M1 |
| Skill | name | Recruiter, delivery manager, admin | M2 |
| Position | project code name, title, skills, location, status, date opened | Recruiter | M2 |
| Candidate | name, work email, position, stage | Recruiter | M3 |
| Interview feedback | candidate, author, date, recommendation, note | Its author | M3 |
| Bench person | name, work email, skills, location (optional), free date, on bench or left | Delivery manager | M4 |

Matches and dashboard figures are worked out when shown, not stored.

## Roles and rights
| | Recruiter | Delivery manager | Admin |
|---|---|---|---|
| Positions | add, edit | view | add, edit |
| Candidates and stages | add, edit | view | add, edit |
| Interview feedback | view, add, edit own | view, add, edit own | view, add, edit own |
| Bench | view | add, edit | add, edit |
| Skills | add | add | add, rename |
| Matches, dashboard | view | view | view |
| CSV download | lists they can view | lists they can view | all lists |
| Users, change log | no | no | yes |

The server checks every right, not only the screen.

## Decisions
| Decision | Reason |
|---|---|
| One company, no separate tenants | The request names one company |
| Admin creates users; no self sign-up | Staff only |
| No email is sent; admin gives a temporary password that must be changed at first sign-in | No email service was asked for |
| Nothing is deleted. Positions are cancelled, candidates rejected, bench people marked left, users deactivated; each can be set back | History and the change log stay complete |
| No bulk edit, bulk delete or import | Not asked for; avoids mass mistakes |
| One shared skill list, no two names differing only in capitals | Matching needs one spelling |
| One position is one seat | Age and filling stay clear |
| Matching suggests and never blocks outside hiring | A person decides |
| The change log starts in M1; every later module writes to it | "Every change is recorded" |
| The change log never holds passwords | Security |
| CSV cells that a spreadsheet would run as a formula are made harmless | Downloads are opened in spreadsheets |
| Note fields remind users: nothing about health, salary or identity numbers | The request's data limit |
| Only made-up sample data | The request's rule |

## Left out
- CV or file uploads.
- Email, calendar and interview scheduling.
- Project and assignment planning beyond the bench.
- A careers page or candidate access.
- Single sign-on and self-service password reset.
- Import from other systems.
- Erasing people and automatic retention limits. These would be needed before any real person's data were used.

## Open questions
None of these changes the modules. The plan uses the answer in brackets.
1. May delivery managers see candidates and interview feedback? (Yes, and add feedback.)
2. Can one candidate be considered for several positions at once? (No; add them once per position.)
3. Should bench people have a location? (Yes, optional; it is shown in matches and does not exclude anyone.)
4. Should a bench person who is not yet free be suggested? (Yes, with the free date shown.)
5. Should everyone see the change log? (No, admin only, because it repeats interview notes.)
