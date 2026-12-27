# Security review: T-006, filter the positions list by status and skill

## In short
The change is safe: I found no threat. Both new filter values are checked on the server and passed to the database as parameters, and the list and count still run inside the signed-in user's company. I read the code and ran no tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/position/PositionController.java` | `GET /api/positions` takes `status` and `skill` from the caller. The company still comes from who is signed in | None: who may call is unchanged in `SecurityConfig` |
| `backend/src/main/java/com/wissen/product/position/PositionFilter.java` | Turns the two texts into a known status and an id, or answers 400 with a fixed text | None: nothing sent is echoed back |
| `backend/src/main/java/com/wissen/product/position/PositionRepository.java` | List and count share fixed filter SQL with bound parameters | None: no caller text in the SQL, and row level security covers both tables, so another company's skill id matches nothing |
| `backend/src/main/java/com/wissen/product/position/PositionRules.java` | The check of how an id is written moves into `id()` | None: same pattern, and a missing id is still skipped |
| `backend/src/main/java/com/wissen/product/position/PositionService.java` | Passes the filter on, inside `scope.call(company, ...)` | None: same company scope as before |
| `backend/src/main/java/com/wissen/product/position/PositionStatus.java` | Looks up a status by its exact name | None: only the four known values |
| `frontend/src/App.tsx` | The position screens move under one shared parent route | None: each screen keeps its role check |
| `frontend/src/features/positions/PositionFilters.tsx` | Two pick lists, filled from `GET /api/skills` | None: skill names are shown as plain text |
| `frontend/src/features/positions/PositionsArea.tsx` | Keeps filters and page in memory only | None: gone when the screens close, also at sign-out |
| `frontend/src/features/positions/PositionsPage.tsx` | Asks for the filtered list and goes back to the last page | None: the server checks every call |
| `frontend/src/features/positions/view.ts` | Builds the query text with `URLSearchParams` | None: values are encoded |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Still holds after the change to `PositionRules.java`: `ids.size() > MOST_IDS_READ` there, and the early refusal in `PositionService.add` |

## Handled well
- `PositionController` takes the company only from the signed-in user.
- The filter SQL is one constant with `:status` and `:skill` bound as parameters.
- Row level security on `positions` and `position_skills` limits the filter to the company in scope.
- `SecurityConfig` refuses any call under `/api/positions/**` that it doesn't name.
