# The admin can reactivate a user and download the user list (T-007)

## Why
A deactivated user could not get access back, and there was no user list file (REQ-15, REQ-25, REQ-26, REQ-28.b). Neither call existed.

## Plan
1. `POST /api/team/{id}/reactivate`: change only the status, and log it.
2. `GET /api/team/csv`: the list's own query and order, through the existing `CsvDownload`.
3. Screens: "Download CSV" on User management, "Reactivate user" on the edit page, as in the prototype.
4. Unit tests for a made-up list and the two screens.

## What changed
| File | Change |
| --- | --- |
| `TeamController`, `TeamService`, `AccountRepository` | The two calls. A lock and ended sign-ins stay as they are; reactivating an active user gives 204 and no entry. |
| `Reactivate.tsx`, `EditUserPage.tsx` | "Access" section for a deactivated user. |
| `UserListDownload.tsx`, `TeamPage.tsx` | Download button, with messages for success and failure. |
| `CsvDownloadTest.java` (new), `EditUserPage.test.tsx`, `TeamPage.test.tsx` | Unit tests. |

`CsvDownload` already did what was needed and is unchanged.

## How it was tested
- Before the change, 5 of the 6 tests in `Req15ReactivateTest`, `Req25UserCsvTest` and `Req26FormulaTest` failed. The sixth (REQ-25.b) is meant to pass already.
- All back-end tests: 98, no failures. All screen tests: 36, all pass. The screen build and its type check pass.
- In the closed box, a plain `mvn test` gives 5 errors in `PasswordResetTest`: Mockito cannot attach itself to Java. The full run above loaded its agent through `JAVA_TOOL_OPTIONS=-javaagent:<byte-buddy-agent jar>`. No file was changed for this.
- New unit tests: `CsvDownloadTest.makes_formula_cells_of_any_list_harmless`, "reactivates a deactivated user and says so", "says that the download of the user list failed".
- Not checked: the screens in a real browser, including at 360 px.

## Returned: a hidden test for REQ-17.a fails
No code changed. I can't see the test, so its cause is a judgement, not a finding.
- REQ-17.a covers a change of role, email or password. From reading the code, a new role or email ends the sign-in, and so does the old `reset-sign-in` call.
- The design's call for a new password, `POST /api/team/{id}/temporary-password`, does not exist yet. T-008 builds it, and its "done when" includes ending all the user's sign-ins. I think the test waits for this call.
- Run again now: all 36 screen tests pass, including the earlier hidden test for REQ-17.a. Of 98 back-end tests, 93 pass; the other 5 are the `PasswordResetTest` errors described above (this time without the Java agent, so they were not run).

## Risk
Low. Both calls are under `/api/team/**`, so only admins reach them. A reactivated user who was locked stays locked until the 15 minutes end, which is intended.

## What I noticed
In the prototype, "Deactivate" is on the edit page and asks for confirmation. In the app it is a button in the user list with no confirmation. I left it there, so deactivating and reactivating are now in different places.
