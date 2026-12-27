# Security review: List positions and open one from the list (T-005)

## In short
The change is safe, and I found no threats. The new list call is limited to the three roles, takes the company only from the signed-in user, and reads count, positions and skills inside that company's scope. This comes from reading the code; I ran no tests and no app.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | `GET /api/positions` is opened to admin, recruiter and delivery manager | None: a Member is not listed, and unnamed calls are still refused |
| `backend/src/main/java/com/wissen/product/position/PositionController.java` | New list call with a page number from the caller | None: the company comes from the sign-in, and only the page is taken from the caller |
| `backend/src/main/java/com/wissen/product/position/PositionRepository.java` | New count and page queries; skills read for many positions at once | None: values are passed as parameters, and row level security covers all three tables |
| `backend/src/main/java/com/wissen/product/position/PositionService.java` | Pages of 50 inside the company's scope | None: a page below 1 is refused, and the page size is fixed |
| `frontend/src/App.tsx` | New screen `#/positions` | None: a Member sees "not allowed", and the server checks the call itself |
| `frontend/src/api/types.ts` | A type for one page | None: no behaviour |
| `frontend/src/components/Layout.tsx` | "Positions" link for the three roles | None: only a link |
| `frontend/src/features/home/HomePage.tsx` | "Positions" tile | None: only a link |
| `frontend/src/features/positions/AddPositionPage.tsx` | Cancel is a button that goes to the list | None: it saves nothing |
| `frontend/src/features/positions/PositionPage.tsx` | Link back to the list, status badge | None: shows the same data as before |
| `frontend/src/features/positions/PositionsPage.tsx` | Shows positions with text typed by users | None: the text is shown as text, not as HTML, and the cached list is removed on sign-out |
| `frontend/src/features/positions/StatusBadge.tsx` | Shows the status in words | None: fixed values only |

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
- The company for the list comes from `user.companyId()`, and all its queries run inside `scope.call`.
- The `denyAll` rule for `/api/positions/**` and `/api/skills/**` stays after the named calls. The changed line in `SkillTest`, which a person approved, still checks an unnamed call.
- The page size is set by the server, so a caller can't ask for every position at once.
- A Member is refused by the server, not only by the screen.
