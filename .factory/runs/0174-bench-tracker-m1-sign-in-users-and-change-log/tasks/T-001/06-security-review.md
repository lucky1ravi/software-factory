# Security review: T-001, database for the new roles and the change log

## In short
The change opens no hole: it adds no way in, gives the app's database login no new right and adds no table. The login still cannot delete or empty `users`, or change, delete or empty `history`. This comes from reading the code; I ran no tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/resources/db/migration/V4__users_and_change_log.sql` | Two more roles allowed in the table, length limits, a unique email index, new nullable columns in `history`, and `actor_id` may be empty | None: no grant or row rule changes, and no call can give the new roles yet |
| `backend/src/test/resources/db/sample/V4.sql` | Made-up rows for the upgrade test | None: test data only, with made-up addresses and no usable password hash |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Not part of this change |
| 5 | Not part of this change |

## Handled well
- `V1__base.sql` grants the app's login only SELECT, INSERT and UPDATE on `users`, and SELECT and INSERT on `history`. V4 adds nothing to that, and the new columns fall under the same rights.
- The trigger `history_is_final` and the `own_company` policy on `users` and `history` stay as they were.
- `SecurityConfig` lets only `ADMIN` and `MEMBER` use `/api/**`, so the new roles get nothing until a later task names them.
- `DatabaseRulesTest` tries the forbidden commands with the app's own login.
