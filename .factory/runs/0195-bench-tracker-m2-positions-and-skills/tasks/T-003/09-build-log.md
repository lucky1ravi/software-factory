# A position can be added and opened through the server (T-003)

## Why
The app had skills but no calls for positions, so REQ-13.a (a new skill used on a position) failed.

## Plan
1. New `position/` package: controller, service, repository, input rules, a settable clock.
2. Look up sent skills in one query; save position, skills and log entries in one `CompanyScope`.
3. Name the three calls in `SecurityConfig`; add "Position" to the log filter.
4. Add unit tests, then run all tests.

## What changed
| File | Change |
| --- | --- |
| `position/*` (new) | `POST /api/positions`, `GET /api/positions/{id}` and `/today` (India's day, from a `Clock` bean); all input rules; six "Position" log entries |
| `skill/SkillRepository` | `withIds`: the sent skills of this company, in one query |
| `config/SecurityConfig` | Recruiter and admin add; those two and delivery manager open. Everything else under positions stays refused |
| `LogFilters.tsx` | Offers "Position" |
| `position/PositionTest` (new) | 7 tests |

Access by role and the change log cover P6.

## How it was tested
- Backend: 169 tests, 0 failures, with Mockito attached by `JAVA_TOOL_OPTIONS=-javaagent:…mockito-core-5.24.0.jar`. Without it, this box can't start Mockito: the tests that mock (older ones and `PositionTest`) fail to load. No file was changed for this.
- Screens: 72 of 72 pass, but the command exits with 1 here: Vitest reads an empty `package.json` that the closed box puts in the folder above `app/`.
- New in `PositionTest`: India's day and tomorrow; all problems at once; another company's skill and position; over 100 ids without a lookup; same form twice and `POSITION_ADDED` with the six log entries; delivery manager refused; nothing saved when the log fails.

## Risk
Low. Only new calls; no database change. Nothing on screen uses them yet (T-004). A position sent again after someone has changed it gets `POSITION_ADDED`.

## What I noticed
Nothing.
