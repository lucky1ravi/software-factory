# Design: Bench Tracker M2, positions and skills

## In short
Bench Tracker gets screens and server calls for positions and one shared skills list. They are built inside the app that is there, with three new tables in its database. It runs where the app runs today and adds US$0 a month. Every change is written to the existing change log in the same transaction, or it isn't made. The easiest thing to get wrong is two people saving the same position: the second save must be refused, also when the page has quietly loaded newer data in the background.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21, Spring Boot, plain SQL with `JdbcClient` | Used today |
| Screens | React, TypeScript, Tailwind, TanStack Query | Used today |
| Database | PostgreSQL 16 with row level security, changed by Flyway | Used today |
| Change log and CSV | The app's own `History` and `CsvDownload` | Used today, and made to be shared |
| Tests | JUnit, Vitest, Playwright | Used today |

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| `position/` in the back end (new) | – | `PositionController`, `PositionService`, `PositionRepository`, and one class with the input rules |
| `skill/` in the back end (new) | – | `SkillController`, `SkillService`, `SkillRepository`. M4 will use the same list |
| Text helper in `web/` (new) | – | One place that cleans a text and makes its comparison key, used for skills and locations |
| `SecurityConfig` | Names the admin calls; every role may use the rest of `/api/**` | Also names each new call with its roles, before the `/api/**` line. Any other call under `/api/positions/**` and `/api/skills/**` is refused |
| `History` | Records changes to users | Unchanged. Gets entries of the kinds "Position" and "Skill" |
| `CsvDownload` | Writes two files | Unchanged. Also writes `positions.csv` |
| `ApiErrors` | Answers known problems | A database failure also gets a plain 500 answer, and is written to the program log |
| `features/positions/` (new) | – | List with filters, one position, one form for adding and editing |
| `features/skills/` (new) | – | Skills screen. Rename is there for admins only |
| `App`, `Layout`, `HomePage` | Links for admins only | "Positions" and "Skills" for the three roles, in the top bar and on the home page. The Member role keeps the home page it has |
| `LogFilters` | Offers "User" | Offers "Position", "Skill" and "User" |
| `api/client.ts` | An error has a status and a text | It also has the `code` and the list `errors`. A `put` is added next to `patch` |
| `e2e/`, sample rows, database tests | Cover users and the change log | Also cover the new screens, tables and refused deletes |

New addresses of screens: `#/positions`, `#/positions/add`, `#/positions/:id`, `#/positions/:id/edit` and `#/skills`. Someone without the right sees the existing "You can't open this page".

## Main flow
```mermaid
sequenceDiagram
  Recruiter->>Page: Edit a position
  Page->>App: GET the position
  App-->>Page: Values and version 3
  Recruiter->>Page: Change the status, Save
  Page->>App: PUT all values and version 3
  App->>Database: Lock the position
  alt Version is still 3
    App->>Database: Save, set version 4, add the change log entries
    App-->>Page: The saved position
    Page-->>Recruiter: "Position saved"
  else Someone else has saved
    App-->>Page: 409 POSITION_CHANGED, nothing saved
    Page-->>Recruiter: "Someone else changed this position", Load the new values
  end
```

## API
"All three" means recruiter, delivery manager and admin. Every call answers 401 to someone who is not signed in, and 403 to another role, Member included.

| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `GET /api/positions?page=&status=&skill=&location=` | All three | One page of 50: `entries`, `total`, `pages`. An empty filter filters nothing | 400 for a page below 1, an unknown status or an unreadable skill id | REQ-6, REQ-7, REQ-8, REQ-9 |
| `GET /api/positions/csv?status=&skill=&location=` | All three | `positions.csv` with every match, in the order of the list | 400 as above | REQ-11 |
| `GET /api/positions/locations` | All three | A list of texts: each location in use, once | – | REQ-9 |
| `GET /api/positions/today` | All three | `{"date":"2026-12-27"}`, today in India by the server's clock | – | REQ-2 |
| `GET /api/positions/{id}` | All three | One position | 404 when it doesn't exist or belongs to another company, 400 when the id is unreadable. The page says "not found" for both | REQ-10 |
| `POST /api/positions` | Recruiter, admin | Adds a position. 201 with the saved position | 400 with `errors`; 409 `POSITION_ADDED` when this id is already saved with other values | REQ-1, REQ-2, REQ-17 |
| `PUT /api/positions/{id}` | Recruiter, admin | Replaces all fields. 200 with the saved position | 400 with `errors`; 404; 409 `POSITION_CHANGED` when `version` is not the current one | REQ-2, REQ-3, REQ-4, REQ-5, REQ-17 |
| `GET /api/skills` | All three | All skills, by name: `[{"id","name"}]` | – | REQ-8, REQ-12 |
| `POST /api/skills` | All three | `{"name"}`. Adds a skill. 201 with `{"id","name"}` | 400 for an empty or too long name; 409 `SKILL_EXISTS`, naming the skill that is there | REQ-13, REQ-14, REQ-18 |
| `PATCH /api/skills/{id}` | Admin | `{"name","oldName"}`. Renames. 200 with `{"id","name"}` | 400; 404; 409 `SKILL_CHANGED` when the skill is no longer called `oldName`; 409 `SKILL_EXISTS` | REQ-15, REQ-18 |

**A position in an answer:** `id`, `codeName`, `title`, `skills` (each with `id` and `name`, by name), `location`, `status`, `dateOpened` (such as `2026-12-27`), `version`.

**A position that is sent:** `codeName`, `title`, `skillIds`, `location`, `status`, `dateOpened`. Adding also sends `id`, which the form made. Editing also sends `version`.

**Status:** `OPEN`, `ON_HOLD`, `FILLED`, `CANCELLED`. People read "open", "on hold", "filled" and "cancelled" on the screens, in the CSV and in the change log.

**Refused input (400):** the server finds every problem at once and answers `errors`, a list of sentences in the order of the form, and `detail`, the first of them. The form shows them all. The sentences are those of the prototype, such as "Code name is missing." or "Code name can be at most 60 characters (it has 61)." Only the server holds these rules.

`GET /api/history` and its CSV keep their shape. They already take `kind=Position` and `kind=Skill`.

## Easy to get wrong
- **The version of an open form.** The form takes its values and `version` once, when it opens. TanStack Query loads data again in the background; that must not change an open form or its version, or the second person would overwrite the first. Only "Load the new values" replaces them, with a fresh `GET`.
- **Change and log together.** Each save is one `CompanyScope` transaction: lock the row, compare, write, add the entries. If an entry can't be written, everything is undone and the answer is a 500 with a text. Today a database failure goes to Spring's error page, which `SecurityConfig` doesn't allow, so the 500 must come from `ApiErrors`. The form says "Save failed" for every error that isn't one of the 400 or 409 answers, also for one that isn't JSON.
- **Save pressed twice, or pressed again after a lost answer.** The form makes one id when it opens and keeps it until it closes. The insert does nothing when that id exists. The server then answers with the stored position if the values are the same, without a new log entry, and otherwise refuses with `POSITION_ADDED` and the form links to the saved position. The Save and Add skill buttons are also off while a call runs. Two forms have two ids, so equal positions stay possible.
- **Another company's skill.** PostgreSQL doesn't apply row level security when it checks a foreign key. So the links between tables include `company_id`, and the service checks that each sent skill is visible to this company. An unknown one gets a 400.
- **One cleaned text, one key.** The server removes surrounding white space, also non-breaking spaces and tabs, before any check. It refuses control characters inside a text. The key for comparing is that text in small letters, made in Java with `Locale.ROOT` and stored. The database's own `lower()` depends on how a server is set up, so don't use it here.
- **Two people add or rename to the same skill name.** A unique rule on company and key decides. The loser gets `SKILL_EXISTS`, not a 500. A rename locks the skill first, then compares `oldName`, then writes. Changing only the capitals of its own name works.
- **A rename is not a change to positions.** It doesn't touch `position.version`. A position save compares skills by id. The old and new skill texts for its log entry come from one single read of the names, so a rename at that moment makes no false entry.
- **Today is India's day.** The server works it out with the zone `Asia/Kolkata`, from a clock that a test can set. The add form asks for it freshly each time, and never takes it from the browser or the cache. The check on saving uses the server's day at that moment.
- **The form must let people pass a limit.** It has no `maxLength` that cuts text, and lets an eleventh skill be picked, so that the refusal can say which limit was passed. Enter in "New skill" adds the skill and doesn't save the position.
- **The same filter for list, count and file.** They share one piece of SQL. Order: date opened, newest first, then the one added last. A new filter goes to page 1. If the page no longer exists, the screen goes to the last one. Filters and page stay while the person opens a position and comes back, and are gone after they leave Positions or sign out.
- **Say soon that something failed.** "Not found" and "could not load" must not wait for the usual three repeats of a query. Offline, an older list from the cache must not hide the message.
- **Entries in the change log.** A new position gets one entry for each of its six fields, with an empty old value. An edit gets one for each changed field. A save that changes nothing adds none and keeps the version. The record is called "code name, title", as they are after the change. Fields are "Code name", "Title", "Skills", "Location", "Status" and "Date opened"; a skill has "Name".

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Open or filter the list | 95 of 100 calls in under 500 ms | Backend test with 2,000 made-up positions of 10 skills each |
| Save a position or a skill | 95 of 100 calls in under 500 ms | The same data, 100 saves |
| Download all positions | 2,000 positions in under 3 seconds | The same data, no filter |
| List and Skills screen on a phone | No sideways scrolling at 360 px | Playwright at 360 px, with the longest values and 10 skills |

`e2e/load.mjs` calls without signing in, so it doesn't measure these. How long the app may be down and how much data may be lost stay as they are today: the database keeps 7 days of backups.

## What I assumed
- About 30 users, 300 new positions a year, at most 2,000 positions and 300 skills after some years. The requirements give no numbers.
- Field names in the change log start with a capital, like today's "Name" and "Status". The prototype shows them in small letters.
- The CSV has dates as `2026-12-27`, and the change log as "27 Dec 2026", both as in the prototype.
- Skills and locations are ordered by their text in small letters. A name that starts with an accented letter comes after z.
- If an edit was saved but its answer was lost, saving again says that someone else changed the position. Loading the new values then shows the person's own change. Nothing is lost or saved twice.
- "No positions match" is shown when a filter is set, and "There are no positions yet" when none is.
- Duties for personal data: access by role and a log of changes meet P6. Test data is made up (P10). There is no deleting after a set time (P5), because the product plan leaves it out until real people's data is used.
- The code map and the code agree on everything that this design uses. I read the code but ran nothing.

## Not needed now
- A decision record (ADR): the app and the product plan already settle where data lives, how parts talk and who sees what.
- A search engine or extra indexes: 2,000 rows are few for PostgreSQL.
- A cache or queue: nothing here is slow or runs later.
- A table of locations: they are typed freely, and the filter reads them from the positions.
- A new library: the form uses what the browser and the app have.
- Changes in `infra/`: none.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | `POST /api/positions` for recruiters and admins, all rules on the server, one id for each form against double saves. The form keeps what was typed after any refusal |
| REQ-2 | `GET /api/positions/today` fills the new form. The server refuses an empty or future date by India's day |
| REQ-3 | `PUT /api/positions/{id}` with the same rules. Delivery managers get no Edit and a 403 |
| REQ-4 | Status is a field of the same `PUT`, any value to any other. The date opened changes only if the person changes it |
| REQ-5 | The `version` of the position, compared under a lock; 409 and "Load the new values" |
| REQ-6 | `GET /api/positions`, 50 on a page, inside the company's scope. Links for the three roles, cards on a phone |
| REQ-7 | The `status` filter, combined with the others |
| REQ-8 | The `skill` filter, offering `GET /api/skills` |
| REQ-9 | The `location` filter by the stored key, offering `GET /api/positions/locations` with the first spelling |
| REQ-10 | `GET /api/positions/{id}`, with 404 also for another company's position |
| REQ-11 | `GET /api/positions/csv` through `CsvDownload`, with the filters of the list and skills separated by "; " |
| REQ-12 | `GET /api/skills` and the Skills screen |
| REQ-13 | `POST /api/skills` for all three, with the unique rule in the database |
| REQ-14 | The form calls the same `POST /api/skills` at once and selects the new skill |
| REQ-15 | `PATCH /api/skills/{id}` for admins, with `oldName`. Positions hold the skill's id, so they show the new name |
| REQ-16 | No delete on any screen or call, and the app's database login has no right to delete positions or skills |
| REQ-17 | `History` entries of the kind "Position" in the same transaction, and the new choice in the filter |
| REQ-18 | `History` entries of the kind "Skill", one for each add or rename, and the new choice in the filter |
