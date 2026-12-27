# T-001: the database can hold skills and positions

## Why
The app had no tables for positions or skills. The later tasks of this run need them.

## Plan
1. Add `V5__positions_and_skills.sql` as in `05-data-model.md`.
2. Add made-up sample rows for `UpgradeTest`.
3. Extend `DatabaseRulesTest` with the refused deletes, and the one that is allowed.

## What changed
| File | Change |
| --- | --- |
| `db/migration/V5__positions_and_skills.sql` (new) | Tables `skills`, `positions`, `position_skills`, each with row level security `own_company`. Links between them include `company_id`. No existing table is touched. |
| `db/sample/V5.sql` (new) | One made-up row for each new table. |
| `DatabaseRulesTest.java` | The app's login is refused delete and truncate on `skills` and `positions`, and truncate on `position_skills`. It may delete from `position_skills`. |

Nothing changes on screen.

## How it was tested
The task has no acceptance tests.
- Backend, all tests: 151 run, no failures, 7 errors in `ParallelSecondFactorTest` and `PasswordResetTest`, where Mockito could not start its mock maker. Those two classes, run again with `JAVA_TOOL_OPTIONS=-javaagent:<byte-buddy-agent jar>`, passed. So the errors come from the build box.
- `DatabaseRulesTest` (11 tests, 5 new refusals and 1 new permission among them) and `UpgradeTest` passed.
- Screen tests: 68 of 68 passed. The command still exits with 1, because of an empty `package.json` in the folder above `app/`. No screen file was changed.

## Risk
Low. Only new tables, which the old app does not use.

## What I noticed
- The empty `package.json` above `app/` and the Mockito start-up error belong to the build box, not to the app.
