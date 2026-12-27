# Security review: T-003, add a position and open it through the server

## In short
The change is safe: the server checks role and company on all three new calls, and I found no threat to report. A position, its skills and its log entries are saved together or not at all. This comes from reading the patch and the code around it; I ran no code or tests. As the design already says, the change log still has no time limit for staff names (P5), which must be settled before real people's data is used.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | Names the three new calls with their roles, ahead of the rule that refuses all other position calls | None: only admin and recruiter can add; Member is refused |
| `backend/src/main/java/com/wissen/product/position/ClockConfig.java` | A server clock for today's date | None: the caller can't set it |
| `backend/src/main/java/com/wissen/product/position/Position.java` | The answer for one position, and the comparison for a repeated save | None: holds no company or user data |
| `backend/src/main/java/com/wissen/product/position/PositionController.java` | Three new calls | None: company and actor come from who is signed in |
| `backend/src/main/java/com/wissen/product/position/PositionRepository.java` | Writes and reads positions and their skills | None: values are bound parameters, used inside the company's scope |
| `backend/src/main/java/com/wissen/product/position/PositionRules.java` | Input rules, and the limit on skill ids | None: all checked on the server, and errors don't repeat the typed text |
| `backend/src/main/java/com/wissen/product/position/PositionService.java` | Saves position, skills and log in one transaction; answers a repeated save | None: another company's position is neither returned nor changed |
| `backend/src/main/java/com/wissen/product/position/PositionStatus.java` | The four statuses | None: only these names are accepted |
| `backend/src/main/java/com/wissen/product/skill/SkillRepository.java` | Looks up sent skill ids in one query | None: the company's scope hides other companies' skills |
| `frontend/src/features/history/LogFilters.tsx` | Offers "Position" in the log filter | None: the change log stays for admins only |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | `new History.Subject("Position", position.id(), ...)` in `backend/src/main/java/com/wissen/product/position/PositionService.java` puts the position's id on each entry. Cancelling comes with editing, a later task |
| 3 | Not part of this change. The new position texts also go through `CleanText.of`, which refuses invisible format characters and normalises to NFC |
| 4 | For `POST /api/positions`: `MOST_IDS_READ` refuses more than 100 ids before the company's transaction in `PositionService.add`, and `SkillRepository.withIds` looks up the rest in one query. `PUT` is not part of this change (T-008) |

## Handled well
- Each sent skill must be visible to this company before it is linked, and the database links include `company_id`.
- Other calls under `/api/positions/**` are refused, so a later call is closed until it is named with its roles.
- A repeated id returns the stored position only when all values match; otherwise the 409 shows none of them.
- A refused or failed save rolls back the position, its skills and the log entries together.
