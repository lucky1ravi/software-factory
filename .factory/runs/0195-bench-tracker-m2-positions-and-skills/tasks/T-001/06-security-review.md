# Security review: T-001, tables for skills and positions

## In short
The change is safe: I found no threat. The three new tables keep companies apart with row level security and links that include `company_id`, and the app's login gets only the rights that the data model names. I read the code but did not run the tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/resources/db/migration/V5__positions_and_skills.sql` | Three new tables with their row level security, links and rights for the app's login | None: `own_company` on all three, no delete on skills and positions |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change (the limit of 1,000 skills is in T-002) |
| 2 | Not part of this change (writing the log entry with the position's id is in T-003) |
| 3 | Not part of this change (cleaning of names is in T-002) |
| 4 | Not part of this change (the limit on skill ids is in T-003 and T-008) |

## Handled well
- Each new table has row level security with `own_company`, for reading (`USING`) and writing (`WITH CHECK`).
- `position_skills` links by `(company_id, id)` on both sides, so a position can't be joined to another company's skill.
- The app's login can't delete or empty `skills` and `positions`, and can't empty `position_skills`; `DatabaseRulesTest` has cases for this.
