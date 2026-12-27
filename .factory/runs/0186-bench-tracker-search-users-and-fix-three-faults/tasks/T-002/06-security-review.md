# Security review: ask before deactivating, and wrap long names (T-002)

## In short
I found no security hole in this change. It adds a confirmation and line wrapping on the screens and one invented user for the screen pictures, and it changes no server code, so who may deactivate whom is decided as before. I read the code and did not run the app or its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/team/ConfirmDeactivate.tsx` | New dialog that sends the existing deactivate call, with the anti-forgery token, after a confirmation | None: the server still checks the company, an active admin, the last admin and the own account; the name is shown as plain text |
| `frontend/src/features/team/MemberList.tsx` | Deactivate now opens the dialog instead of calling the server; long values wrap | None: same data, shown as text |
| `frontend/src/features/team/EditUserPage.tsx` | Nothing, only wrapping of a status message | None: layout only |
| `frontend/src/features/team/Reactivate.tsx` | Nothing, only wrapping of a status message | None: layout only |
| `frontend/src/features/history/LogFilters.tsx` | Nothing, only the layout of the filters | None: layout only |
| `e2e/tour-data.mjs` | Adds one more user with a very long name and email, for the screen pictures | None: invented `example.com` data (P10), with the same test password as the two users already there |

## Threats
None

## Agreed fixes
None

## Handled well
- The server locks the active admins before a deactivation, so two admins confirming at once can't leave the company without one (`TeamService.deactivate`).
- A repeated deactivation writes no second change log entry that says something changed, because the old and new status are the same, so the screen's disabled button is not the only guard (P6).
- The deactivate call goes through `post` in `api/client.ts`, which adds the anti-forgery token.
- Names are put into the dialog as React text, never as HTML.
