# Data: Bench Tracker M2, positions and skills

## Tables
All three are new. Each has row level security with the rule `own_company`, like `users`.

### skills (new)
| Column | Type | Rules |
| --- | --- | --- |
| id | uuid | Primary key |
| company_id | uuid | Not empty, refers to `companies` |
| name | text | 1 to 50 characters, without surrounding spaces |
| name_key | text | Not empty. The name in small letters, made by the app |

- Unique: `(company_id, name_key)`, so two skills can't differ only in capitals or surrounding spaces.
- Unique: `(company_id, id)`, for the link from `position_skills`.
- The app's login may read, add and change rows. It may not delete them.

### positions (new)
| Column | Type | Rules |
| --- | --- | --- |
| id | uuid | Primary key. The form makes it, so that one form adds one position |
| number | bigint | Given by the database, always rising. Tells which was added first |
| company_id | uuid | Not empty, refers to `companies` |
| code_name | text | 1 to 60 characters. May repeat |
| title | text | 1 to 100 characters |
| location | text | 1 to 100 characters, as typed, without surrounding spaces |
| location_key | text | Not empty. The location in small letters, made by the app, for the filter |
| status | text | `OPEN`, `ON_HOLD`, `FILLED` or `CANCELLED` |
| opened_on | date | Not empty. The app refuses a day after today in India |
| version | int | Starts at 1. Goes up by 1 with each save that changes something |

- Unique: `(company_id, id)`, for the link from `position_skills`.
- The app's login may read, add and change rows. It may not delete them.

### position_skills (new)
| Column | Type | Rules |
| --- | --- | --- |
| company_id | uuid | Not empty |
| position_id | uuid | With `company_id`, refers to `positions (company_id, id)` |
| skill_id | uuid | With `company_id`, refers to `skills (company_id, id)` |

- Primary key: `(position_id, skill_id)`, so a skill is on a position only once.
- The app checks "1 to 10 skills" while it holds the position's row.
- The app's login may read, add and delete rows here. Deleting one only takes a skill off a position, and the change log keeps the old value.

### history (not changed)
It gets rows with the kinds "Position" and "Skill". Their record id is the position's or the skill's id.

## Migration
1. One new file, `V5__positions_and_skills.sql`, makes the tables `skills`, `positions` and `position_skills`, with their rules, row level security and rights. It touches no table that is there. The old version doesn't know the new tables, so it keeps working while the new one starts.
2. No rows are filled in. The lists start empty, and people add skills and positions on the screens.

`UpgradeTest` needs made-up sample rows for the three tables in `db/sample/V5.sql`. `DatabaseRulesTest` also checks that the app's login can't delete or empty `positions` and `skills`.

While a release runs, a new screen may reach the old copy for a moment and say that it could not load. As today, sessions are in memory, so people sign in again after a release.

## Going back
The old version works with the new tables in place, and nothing has to be undone. Leave the tables there: they hold what people entered. After going back, the Positions and Skills screens are missing until the new version returns, and the data is still there then. The change log still shows the new entries under "Any kind", but its filter no longer offers "Position" and "Skill".

## Personal data
- **Who changed a position or a skill, and when** (name and work email of a user). It's needed to say who changed what (P1, P6). It stands only in the change log, which admins alone can read.
- Positions and skills hold no field about a person. Code name, title, location and skill are free text, so someone could type a name there.
- **How long it is kept:** without an end, because the product plan has no deleting. P5 asks for a time limit and a job that deletes; that must come before any real person's data is used.
- Nothing goes to an outside service (P9). Tests and examples use made-up data only (P10).
