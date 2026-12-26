# Security review: Search the user list (T-001)

## In short
The change opens no new hole. It filters, in the browser, the user list that the server already sends to admins, and adds no call, storage or log. I read the code but did not run the app or its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/team/MemberList.tsx` | A search box filters the list from `GET /api/team`. The text stays in the screen's state, and React shows names and emails as text | None: admins see the same data as before, and `/api/team/**` stays admin-only on the server (P6) |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| None | There is no threat model for this run |

## Handled well
- `/api/team/**` is limited to admins in `SecurityConfig`, so hiding users in the browser is not used as access control.
- The search text is not put in the address, browser storage or a call, so names and emails typed there are not kept.
- The search box has `autoComplete="off"`, so the browser is asked not to suggest earlier searches.
