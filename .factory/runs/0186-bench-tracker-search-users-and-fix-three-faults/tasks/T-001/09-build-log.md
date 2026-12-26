# Admins can search the user list (T-001)

## Why
User management listed everyone with no way to find one user (REQ-1 to REQ-4).

## Plan
1. Add a search box to the user list that filters the users already loaded.
2. Say "No users match" when a search finds nobody.
3. Add a unit test for accents, run all tests, read the change.

## What changed
| File | Change |
| --- | --- |
| `frontend/src/features/team/MemberList.tsx` | "Search by name or email" box. The trimmed text must be part of the name or email; capitals don't matter, accents do. "No users match" when nothing fits. The table is re-indented inside that condition. |
| `frontend/src/features/team/TeamPage.test.tsx` | One new test. |

No new server call: the screen filters what `GET /api/team` returns, so a company still sees only its own users. The search text is kept only on the screen. Download CSV is unchanged and holds everyone.

## How it was tested
- Before the change, 12 of the 14 search tests failed because there was no search box.
- Screens: 54 of 54 tests pass, and the type check passes. New unit test: "finds a name whose accent is stored as a separate mark, and not without the accent".
- The screen test command still ended with code 1 here. It reported an invalid (empty) `package.json`, which is in the work folder above `app/`, outside the app.
- Server: 127 tests, 122 pass. The 5 in `PasswordResetTest` could not run here, because the test tool (Mockito) could not attach to Java in the closed box. No server file changed.
- Not checked: the look in a real browser, also at 360 px.

## Risk
Low. Only what the list shows changes. A wrong match would show as a missing or extra user while searching.

## What I noticed
Nothing.
