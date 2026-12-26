# The database can hold the new roles and a change log with old and new values (T-001)

## Why
The starter's database allows only the roles admin and member, and its history has no old or new values.

## Plan
1. Add migration V4 as `05-data-model.md` describes it.
2. Add made-up sample rows for `UpgradeTest`.
3. Test what the app's database login is refused.
4. Run all tests.

## What changed
| File | Change |
| --- | --- |
| `db/migration/V4__users_and_change_log.sql` | Roles `RECRUITER` and `DELIVERY_MANAGER` (`MEMBER` stays), name at most 100, email at most 254, unique index on `lower(email)`, seven new nullable `history` columns, `actor_id` may be empty |
| `db/sample/V4.sql` | A recruiter, a delivery manager and one System log line |
| `data/DatabaseRulesTest.java` (new unit test) | The app login cannot delete or empty users, or change, delete or empty history |

V4 takes no rights away, because the app login never had them (V1 grants none). The design says to leave out what is there already, and the new test proves it.

## How it was tested
T-001 has no acceptance tests.
- **Backend:** all 36 tests pass, including `UpgradeTest` and the 5 new cases in `DatabaseRulesTest`. In this box, Mockito could not attach itself and the 4 `PasswordResetTest` tests failed, also before my change. I ran with `JAVA_TOOL_OPTIONS=-javaagent:<byte-buddy-agent 1.18.17 jar already in ~/.m2>`. No project file was changed for this.
- **Frontend:** the 9 tests pass, but `npm test` ends with code 1 here, before and after. It cannot read an empty `package.json` in the folder above `app/`, which seems to be a placeholder of the box. I changed no frontend file. A clean run is not confirmed here.

## Risk
Low: no row is changed or removed. Until T-002, the add-member form still accepts a name of 101 to 200 characters, but the database now refuses it, so the admin would get an error. T-002 adds the input check.

## What I noticed
- `HistoryController` reads lines joined to `users`, so a line by System (empty `actor_id`) would not show. Nothing writes one yet; T-004 covers it.
- `history.action` and `history.subject` are still required, so `History` must go on filling them (T-004).
