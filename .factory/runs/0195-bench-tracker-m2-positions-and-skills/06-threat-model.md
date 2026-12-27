# Threats: Bench Tracker M2, positions and skills

## In short
The design is safe to build: roles and company are checked on the server, every change is logged with it or not made, and I found no High or Medium threat. The four points below are Low; the request's "never deleted" goes against P5 for the staff names in the change log, which the design already says must be settled before real people's data is used. This rests on the design and the code map, not on the code.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| `GET /api/positions?page=&status=&skill=&location=` | Recruiter, delivery manager, admin | Positions of their company | None: role and company checked |
| `GET /api/positions/csv?status=&skill=&location=` | Recruiter, delivery manager, admin | All matching positions as a file | None: same rights as the list, formulas made harmless |
| `GET /api/positions/locations` | Recruiter, delivery manager, admin | Locations in use | None: same data as the list |
| `GET /api/positions/today` | Recruiter, delivery manager, admin | Today's date in India | None: nothing private |
| `GET /api/positions/{id}` | Recruiter, delivery manager, admin | One position | None: another company's gives 404 |
| `POST /api/positions` | Recruiter, admin | New position, its skills, change log | 4 |
| `PUT /api/positions/{id}` | Recruiter, admin | One position, its skills, change log | 2, 4 |
| `GET /api/skills` | Recruiter, delivery manager, admin | All skills of their company | 1 |
| `POST /api/skills` | Recruiter, delivery manager, admin | Shared skills list, change log | 1, 3 |
| `PATCH /api/skills/{id}` | Admin | One skill's name, change log | 3 |
| Screens `#/positions…` and `#/skills`, also from a forwarded link | Signed-in users with the right role | The calls above | None: the server checks every call |
| `positions.csv` opened in a spreadsheet | Whoever gets the file | Text typed by users | None: `CsvDownload` handles formulas |
| Tables `skills`, `positions`, `position_skills` | The app, our own team | Open seats and skills | None: row level security, no fields about a person |
| Change log entries "Position" and "Skill" | Admins read, the app adds | Who changed what | 2 |
| Program log, database failures | Our own team | Error texts from the database | None: a database failure is no new way in, and `ApiErrors` answers the caller with plain text |

## Threats

### 1. Low: Any of the three roles can fill the shared skills list for good
- Where: `POST /api/skills`, `GET /api/skills`
- Kind: Block the service
- How: A signed-in delivery manager runs a script that adds thousands of made-up skills. Nothing limits how many, the app can't delete them, and every skill picker and filter loads them all. The change log shows who did it, but an admin can only rename them one by one. That all three roles add and nothing is deleted was decided in the requirements; the product owner should think again about a limit.
- Fix: Refuse a new skill with a clear 409 once the company has 1,000 (the design expects at most 300).
- Test: Given a company with 1,000 skills, when a user adds one more, then the answer is 409, and no skill and no log entry is added.

### 2. Low: The change log can't tell two equal positions apart
- Where: Change log entries of the kind "Position"
- Kind: Deny an action
- How: A project has two seats with the same code name and title. A recruiter cancels one of them. The admin sees who cancelled "Falcon, Java developer", but not which of the two. Naming by code name and title is in the requirements (REQ-17), so the product owner should think again if it matters.
- Fix: None needed now. The entries already store the position's id, which our own team can use to tell them apart.
- Test: Given two positions with the same code name and title, when one is cancelled, then its log entry holds that position's id.

### 3. Low: Invisible characters make two skills that look the same
- Where: `POST /api/skills`, `PATCH /api/skills/{id}`
- Kind: Change data
- How: A user adds "Java" with a zero-width character inside. It is not a control character, so it passes, and the list shows "Java" twice for good. Positions can then be put under the wrong one, and the skill filter misses them.
- Fix: The class that cleans a text also refuses invisible format characters (Unicode category Cf) and normalises the text to NFC before it makes the key.
- Test: Given a skill "Java", when a user adds "Ja\u200Bva", then the answer is 400, and no skill is added.

### 4. Low: A very long list of skills is looked up before it is refused
- Where: `POST /api/positions`, `PUT /api/positions/{id}`
- Kind: Block the service
- How: A recruiter sends a hand-made request with hundreds of thousands of skill ids. The server is to find every problem at once, so it may look each one up, during an edit while it holds the position's lock, and keep the app busy.
- Fix: When more than 10 skill ids are sent, look them up in one query or not at all, and refuse a list over 100 before any database work.
- Test: Given a request with 100,000 skill ids, when it is sent, then the answer is 400, and no skill is looked up.

## Handled well
- Each new call is named in `SecurityConfig` with its roles, and any other call under `/api/positions/**` and `/api/skills/**` is refused.
- The links between tables include `company_id`, and the service checks that each sent skill is visible to this company, because foreign keys skip row level security.
- Each change and its log entries are one transaction, and a database failure answers with a plain 500.
- The version is compared under a lock, and an open form keeps the version it opened with.
- The app's database login can't delete positions or skills, and CSV is written only by `CsvDownload`.
