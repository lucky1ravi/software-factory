# The database can now hold a customer's cancellation (T-001)

## Why
There was nowhere to keep why a customer cancelled, or who saved it. Later tasks need these two tables. Nothing that anybody sees changes yet.

## Plan
1. Add the entities `TokenCancellation` and `CancellationLog` with their repositories.
2. Link only from the cancellation to the token, deleted with it by the database. Give the log no links.
3. Check the generated tables on H2 and for PostgreSQL, then run all tests.

## What changed
| File | Change |
| --- | --- |
| `model/TokenCancellation.java` | New table `token_cancellation`: token id as primary key, `ON DELETE CASCADE`, index on `cancelled_at`, reason `varchar(20)`, note `varchar(400)` |
| `model/CancellationLog.java` | New table `cancellation_log`: no foreign key, `token_id` unique |
| `repo/TokenCancellationRepository.java`, `repo/CancellationLogRepository.java` | New, no extra queries yet |

The note column is 400 long, not the 200 of `05-data-model.md`, as the task says: H2 counts an emoji as two. The limit of 200 comes with T-003.

## How it was tested
- All tests of the app: 32 run, 0 failures. They passed before the change too.
- The tables Hibernate created on H2 show the columns, keys, index and cascade above.
- For PostgreSQL I only read the SQL that Hibernate generates with its PostgreSQL dialect. No PostgreSQL server was there.
- No new unit tests: the task adds no logic. No row was saved or deleted through the new classes yet.

## Risk
Low: two new tables that nothing uses yet. The database also restricts `reason` to the four codes. `ddl-auto: update` does not change that rule later, so a fifth reason would need a manual change of the database.

## What I noticed
- `app/` holds no acceptance tests (no `com/smartqueue/acceptance` folder), so none were run. T-001 lists none, but T-002 and T-003 need them.
- The app uses Spring Boot 3.3.5. The design says 3.5.
