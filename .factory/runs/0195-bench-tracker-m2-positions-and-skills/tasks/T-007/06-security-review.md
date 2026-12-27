# Security review: T-007, filter the list by location

## In short
The change is safe: I found no threat in it. The new call and the new filter are limited to the three roles and to the caller's own company, and the typed location reaches the database only as a bound value. I reviewed by reading the code and ran no test or app.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | Names `GET /api/positions/locations` for admin, recruiter and delivery manager | None: same roles as the list, and other calls under `/api/positions/**` stay refused |
| `backend/src/main/java/com/wissen/product/position/PositionController.java` | A new call for the locations, and a `location` parameter on the list | None: the company comes from who is signed in |
| `backend/src/main/java/com/wissen/product/position/PositionFilter.java` | Cleans the typed location and makes its key | None: invisible and control characters get 400 with a fixed text that does not repeat the input |
| `backend/src/main/java/com/wissen/product/position/PositionRepository.java` | A new filter condition and a query for the locations in use | None: the value is bound, and both queries run inside the company scope under row level security |
| `backend/src/main/java/com/wissen/product/position/PositionService.java` | Reads the locations inside `scope.call` | None: the same company scope as the list |
| `frontend/src/features/positions/PositionFilters.tsx` | Shows the locations that users typed in a picker | None: React shows them as text, so they can't run as code |
| `frontend/src/features/positions/PositionsPage.tsx` | A location counts as a set filter | None: only chooses which empty message shows |
| `frontend/src/features/positions/view.ts` | Sends the chosen location to the server | None: `URLSearchParams` encodes it |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Not part of this change |

## Handled well
- Row level security on `positions` keeps both the list and the locations to the company in scope (`V5__positions_and_skills.sql`, `CompanyScope`).
- `.requestMatchers("/api/positions/**", "/api/skills/**").denyAll()` refuses every call under these paths that is not named above it.
- The list and the count share the one `MATCHING` text, with every filter value bound.
- The location filter goes through `CleanText`, the same cleaning and key as when a position is saved.
- The cached locations are removed with the other queries in `App.tsx`, so the next person to sign in does not get them from the cache.
