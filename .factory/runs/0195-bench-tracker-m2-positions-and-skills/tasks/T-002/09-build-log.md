# Recruiters, delivery managers and admins can see and add skills (T-002)

## Why
The app had no skills list: no server address and no screen for it.

## Plan
1. Text cleaning and input errors in `web/`, a plain 500 for database failures.
2. `skill/` controller, service and repository; name the calls in `SecurityConfig`.
3. Skills screen, route, links and the log filter.
4. Unit tests, then all tests.

## What changed
| File | Change |
| --- | --- |
| `skill/*` (new) | `GET` and `POST /api/skills`; a skill and its "Skill" log entry are saved in one transaction; at most 1,000 per company |
| `web/CleanText`, `web/InputException` (new) | One place that trims, normalises (NFC), refuses invisible characters and makes the key; refusals carry `errors` |
| `web/ApiErrors` | A database failure answers a plain 500, on every call. The program log gets the kind of failure, never the database's message, which can repeat stored values |
| `SecurityConfig` | Names the two calls for the three roles; refuses every other call under `/api/skills/**` and `/api/positions/**` |
| `features/skills/*` (new), `App`, `Layout`, `HomePage` | Skills screen, its link in the top bar and on the home page |
| `LogFilters`, `api/client.ts`, `api/types.ts` | Filter offers "Skill"; errors carry `code` and `errors` |

## How it was tested
All back-end tests and all 72 screen tests pass; the screens also build. The new `SkillTest` covers `Ja\u200Bva` (400), cleaning and duplicates, the 1,001st skill (409, nothing added or logged), a failed log entry (500, no skill), and refusals for a Member and unnamed calls.
In this closed box two things needed a way round, without changing the app: Mockito was given as `-javaagent`, and the screen tests ran on a copy of `app/`, because an empty `package.json` in the folder above makes Vitest exit with an error.
Not checked: the look at 360 px in a real browser. The layout wraps and breaks long names.

## Risk
Low. No database change. Database failures on the older calls now also give the new 500 text instead of an error page.

## What I noticed
- A Member who types `#/skills` sees the existing "You can't open this page", whose text speaks only of the admin's pages.
- For T-009: a rename should call `SkillRepository.takeTurns` as an add does, so that the two can't collide on one name.
