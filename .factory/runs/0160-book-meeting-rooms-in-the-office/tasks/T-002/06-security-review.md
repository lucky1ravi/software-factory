# Security review: Sign in with email and password (T-002)

## In short
The change is safe enough for a test app with made-up data: I found no High or Medium hole, and the fixes for threats 4 and 5 are in the code. What is left is Low, mainly that the lock after 5 wrong passwords can be outrun by tries sent at the same moment, as it could before. This review read the change, the code and the infrastructure files; no test or app was run.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/account/Account.java` | Fewer fields; still holds the hash and is not returned by any call | None: stays on the server |
| `backend/src/main/java/com/wissen/product/account/AccountRepository.java` | Reads and writes `app_user` with bound values; counts wrong tries in one statement | 1 |
| `backend/src/main/java/com/wissen/product/account/PasswordResetRepository.java` | Deleted with the email reset | None: the way in is gone |
| `backend/src/main/java/com/wissen/product/account/PasswordRules.java` | Shortest password goes from 12 to 8, as the requirements say | None: decided in the requirements |
| `backend/src/main/java/com/wissen/product/account/RecoveryCodeRepository.java` | Deleted with the second factor | None: removed by a person's decision |
| `backend/src/main/java/com/wissen/product/account/Role.java` | Roles are now staff and manager | None: comes from the database only |
| `backend/src/main/java/com/wissen/product/account/TeamController.java` | Deleted | None: the way in is gone |
| `backend/src/main/java/com/wissen/product/account/TeamService.java` | Deleted | None: the way in is gone |
| `backend/src/main/java/com/wissen/product/auth/ActiveAccountFilter.java` | Each call reads the account again and checks role and password version | None: ends old sessions |
| `backend/src/main/java/com/wissen/product/auth/CompanySignIn.java` | Deleted with the company sign-in | None: the way in is gone |
| `backend/src/main/java/com/wissen/product/auth/MeController.java` | Returns own name and role only | None: the person comes from the session |
| `backend/src/main/java/com/wissen/product/auth/PasswordReset.java` | Deleted | None: the way in is gone |
| `backend/src/main/java/com/wissen/product/auth/PasswordResetController.java` | Deleted | None: the way in is gone |
| `backend/src/main/java/com/wissen/product/auth/RecoveryCodes.java` | Deleted | None: removed by a person's decision |
| `backend/src/main/java/com/wissen/product/auth/SecretCipher.java` | Deleted; no second-factor secrets are kept any more | None: nothing left to lock |
| `backend/src/main/java/com/wissen/product/auth/SignInController.java` | One sign-in call that takes a form, with the limit first | None: limit runs before the password check |
| `backend/src/main/java/com/wissen/product/auth/SignInLimit.java` | New limit of 30 tries a minute per caller address | None: counts the entry that CloudFront adds |
| `backend/src/main/java/com/wissen/product/auth/SignInService.java` | Password alone signs in; one password check per try; lock kept | 1, 2, 3 |
| `backend/src/main/java/com/wissen/product/auth/SignedInSessions.java` | New session number at sign-in | None: a planted session is worth nothing |
| `backend/src/main/java/com/wissen/product/auth/SignedInUser.java` | Holds number, role and password version | None: set by the server |
| `backend/src/main/java/com/wissen/product/auth/Totp.java` | Deleted | None: removed by a person's decision |
| `backend/src/main/java/com/wissen/product/config/CompanyLoginConfig.java` | Deleted | None: the way in is gone |
| `backend/src/main/java/com/wissen/product/config/ProductProperties.java` | Keeps only the first manager's settings | None: no new secret |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | New roles, `/health` open, no saved requests, Secure and Strict token cookie | None: everything not named is refused, and `/health` is meant to be open |
| `backend/src/main/java/com/wissen/product/data/CompanyScope.java` | Deleted; there is one office only | None: no companies to keep apart |
| `backend/src/main/java/com/wissen/product/data/DatabaseGuard.java` | Also refuses a login that owns `app_user` | None: stricter |
| `backend/src/main/java/com/wissen/product/history/History.java` | Deleted, so sign-ins are no longer recorded | 3 |
| `backend/src/main/java/com/wissen/product/history/HistoryController.java` | Deleted | None: the way in is gone |
| `backend/src/main/java/com/wissen/product/setup/FirstAdmin.java` | Makes the first manager; refuses to start without the settings | None: no default password, nothing secret logged |
| `backend/src/main/java/com/wissen/product/web/HealthController.java` | New open call | None: says only that the app runs |
| `backend/src/main/resources/application.yml` | Forwarded headers left as sent; 8 hour sessions; Strict cookie | None: matches the design |
| `e2e/tour-data.mjs` | Adds no records any more | None: test tooling |
| `frontend/public/favicon.svg` | A new picture | None: no script in it |
| `frontend/src/App.tsx` | Sign-in page without a session; page loads anew after signing out | None: names are shown as plain text |
| `frontend/src/api/client.ts` | 10 second limit; form call that sends the anti-forgery value | None: password goes in the body |
| `frontend/src/api/types.ts` | Smaller types | None: types only |
| `frontend/src/components/Brand.tsx` | The name and mark | None: fixed text |
| `frontend/src/components/Layout.tsx` | Shows own name and role | None: plain text |
| `frontend/src/features/history/HistoryPage.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/home/HomePage.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/signin/CodeSetup.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/signin/CodeStep.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/signin/ForgotStep.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/signin/NewPasswordStep.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/signin/PasswordStep.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/signin/RecoveryCodes.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/signin/RecoveryStep.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/signin/ResetPasswordPage.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/signin/SignInPage.tsx` | One form for email and password | None: shows only the server's fixed message |
| `frontend/src/features/team/AddMemberForm.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/team/MemberList.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/team/ResetSignIn.tsx` | Deleted | None: screen is gone |
| `frontend/src/features/team/TeamPage.tsx` | Deleted | None: screen is gone |
| `frontend/src/index.css` | Colours | None: layout only |

## Threats

### 1. Low: Tries sent at the same moment get past the lock (old)
- Where: `backend/src/main/java/com/wissen/product/auth/SignInService.java`
- Line: `if (account.isLocked(clock.instant())) {`
- Kind: Fake identity
- How: A stranger sends 30 guesses for one email at once. Each reads the account before any failure is stored, so all 30 are checked instead of 5, and a right one signs in and clears the lock. The starter did the same, and the limit of 30 a minute still holds, which the design accepted without any lock. Without the second factor, a right password is now enough.
- Fix: Before real data goes in, make `clearFailures` change the row only if it is not locked at that moment, and refuse the sign-in if no row changed.
- Test: Given an account that was locked after its row was read, when the right password is then accepted, then the answer is 401 and the lock stays.

### 2. Low: Anyone can keep the manager locked out
- Where: `backend/src/main/java/com/wissen/product/auth/SignInService.java`
- Line: `accounts.recordFailure(account.id(), TRIES, clock.instant().plus(LOCKED_FOR));`
- Kind: Block the service
- How: A stranger who knows the manager's email sends 5 wrong passwords every 15 minutes. The only manager then can't sign in for as long as it goes on, while open sessions keep working. The starter did the same.
- Fix: Nothing now, as a person decided to keep the lock. The person who approves should think about it again before real use.
- Test: Given a locked account, when 15 minutes have passed, then the right password signs in.

### 3. Low: A successful sign-in leaves no record
- Where: `backend/src/main/java/com/wissen/product/auth/SignInService.java`
- Line: `accounts.clearFailures(account.id());`
- Kind: Deny an action
- How: Someone signs in with a colleague's password and books or cancels. Only refused tries are logged, so nobody can tell later when the account was used. The starter recorded this in its history, which a person decided to remove.
- Fix: Write one log line for each successful sign-in with the account number, and no email or password.
- Test: Given a right password, when the person signs in, then one log line holds the account number and no email.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Nothing was agreed for now. The kept lock of 5 tries adds some protection (see threat 1 above) |
| 2 | Nothing was agreed for now. The limit is called only from `SignInController`, so people already signed in are not affected |
| 3 | Not part of this change: decided before real use |
| 4 | `requestCache(cache -> cache.disable())` and `CookieCsrfTokenRepository` in `SecurityConfig.java`; a session is made only in `SignedInSessions.open` |
| 5 | `passwords.matches(...)` runs once for every try in `SignInService.checkPassword`, against `nobody` when there is no active account |
| 6 | Not part of this change: the three manager actions come in T-003, T-010 and T-011 |

## Handled well
- The sign-in limit runs before any password check, and the load balancer only takes calls with CloudFront's secret header.
- Every call reads the account again, so switching off, a new password or a new role ends the session.
- All refusals give the same answer, and logs hold account numbers, never email or password.
- There is no default password: without a manager and the settings, the app doesn't start.
