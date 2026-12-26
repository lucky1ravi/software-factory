# Admins can add recruiters and delivery managers, who see their home page

## Why
T-002. The app knew only Admin and Member, the home page showed no role, and a taken email had no error code.

## Plan
1. Add the two roles and let them call `/api/**`; user management and the log stay admin only.
2. Check input when adding, answer `EMAIL_IN_USE`, sort the list by name.
3. Home page with role, "not allowed" page, user list as a table, "Add user" screen.
4. Offline saves fail at once with a message.

## What changed
| File | Change |
| --- | --- |
| `Role`, `SecurityConfig` | Recruiter and Delivery manager; Member stays for old rows only |
| `TeamController`, `TeamService` | Name max 100 (not "System"), email max 254, trimmed and small letters; no Member; 409 `EMAIL_IN_USE`; sorted by name |
| `TeamController` (after review) | Refused input answers with what to correct, such as "Enter a name.", never repeating what was typed |
| `MemberList` (after review) | A failed reload says so above the list that is already shown, with "Try again" |
| `PasswordResetController` (after review) | The reset record hides token and password when printed |
| `AppException`, `ApiErrors` | Errors can carry a `code` |
| `SignInController`, `TeamController` | Records with passwords hide them when printed |
| `HomePage`, `Layout`, `NotAllowed`, `App` | Role shown; menu says "User management" and "Change log" |
| `features/team/*` | Table (cards on phones), "Add user" screen replaces the form under the list, own load and save errors, "Deactivate" wording |
| `main.tsx`, `client.ts` | `networkMode: 'always'`, no repeated saves, a no-connection message |
| `TeamTest`, `tour-data.mjs` | Use the new roles instead of Member; the tour also photographs "Add user" |

## How it was tested
- Before: 5 of 9 backend acceptance tests and REQ-9.a failed for the planned reasons.
- After the review fixes: all 49 backend tests and all 14 screen tests pass; the type check and build succeed.
- New tests: four in `TeamTest` and `PasswordResetTest` (Member and "System" refused; spaces and capitals removed; refusal messages; printed reset record) and three in `TeamPage.test.tsx` (load failure; failed reload; offline save sent once).
- In this box only: the backend run needed Byte Buddy's agent given through `JAVA_TOOL_OPTIONS`, because Mockito could not attach itself (4 errors in `PasswordResetTest` without it). `npm test` ended with code 1 although all tests passed, after an error about the empty `package.json` that the box puts in the start folder.
- Not run: the browser tests, the screen tour, and a look at 360 px.

## Risk
Low. The layout was not seen in a browser; check the user table on a phone.

## What I noticed
- Records holding authenticator keys or recovery codes (`Pending`, `Recovery`, `SignedIn`, `Setup`) still print them; the design says they should not.
- The app's colours are the starter's blue; the prototype is teal (`index.css`).
- The home heading stays "Welcome, …" (the browser test needs it); the prototype says "Hello, …".
- The user list does not yet say whether an authenticator is set up, which the design lists for this call. No screen here uses it.
- Edit, reactivate, CSV and the new change log come in later tasks. "Reset sign-in" stays until T-008.
