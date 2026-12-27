# Positions can be edited and their status changed (T-008)

## Why
A saved position could only be read. There was no `PUT` call and no edit screen.

## Plan
1. Add `PUT /api/positions/{id}` for recruiters and admins: lock, compare version, write and log in one transaction.
2. Turn the add form into one form for adding and editing.
3. Add the edit address, the Edit button and "Load the new values".
4. Add unit tests, run everything, read the diff.

## What changed
| File | Change |
| --- | --- |
| `position/` (controller, service, repository, rules, record) | The edit call. An old version gets 409 `POSITION_CHANGED`. Only changed fields are logged. A save that changes nothing keeps the version. More than 100 skill ids are refused before the database is asked |
| `SecurityConfig` | `PUT /api/positions/{id}` for admin and recruiter only |
| `PositionForm.tsx` (was `AddPositionPage.tsx`) | Adds and edits. It keeps the values and version it opened with |
| `EditPositionPage.tsx`, `App.tsx` | New address `#/positions/:id/edit` |
| `PositionPage.tsx`, `NotFound.tsx` | Edit button for admin and recruiter; "not found" is shared with the edit page |
| `api/client.ts` | `put` |

The change log filter already offered "Position", so it needed no change.

## How it was tested
- Server: all tests pass (214, 0 errors). Mockito could not attach itself in the closed box, so I ran them with `JAVA_TOOL_OPTIONS=-javaagent:…mockito-core-5.24.0.jar`. No file was changed for this.
- Screens: all tests pass and the type check is clean. `npm test` still exits with 1 here, because of an empty `package.json` in the work folder, outside `app/`, which vitest trips over.
- New: two tests in `PositionTest` (only changes are logged, version kept, limit of ids and other company on `PUT`) and `EditPositionPage.test.tsx` (background loading doesn't change an open form; load the new values).
- Not run: the browser tests, and no look at the screens at 360 px.

## Risk
Low. No database change. If a second save ever overwrote the first, the change log would show the old value going back.

## What I noticed
`AddPositionPage.test.tsx` now tests `PositionForm` and keeps its old name.
