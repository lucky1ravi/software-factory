# Security review: T-003, sign in, lock and sign-out

## In short
I found no High or Medium hole: the server counts wrong tries under a row lock, keeps the count when it refuses, and ends half-finished sign-ins when the account changes. Two Low points remain, and the first is cheapest to settle before real users exist. I read the code but did not run it or its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/account/AccountRepository.java` | Reads a user with the row locked; `clearFailures` only moved | None: used inside the company's scope |
| `backend/src/main/java/com/wissen/product/account/PasswordRules.java` | Passwords of 12 to 128 characters | None: the server checks it |
| `backend/src/main/java/com/wissen/product/account/TeamService.java` | Password hashes go through the limited calculation places, before the transaction | None: who may call it is unchanged |
| `backend/src/main/java/com/wissen/product/auth/PasswordReset.java` | The same, for reset by email, which is off | None: hash is ready before the transaction |
| `backend/src/main/java/com/wissen/product/auth/PasswordWork.java` | New: 4 calculations at once, 50 waiting for at most 2 seconds | None: a refused try is the same for any email and isn't counted |
| `backend/src/main/java/com/wissen/product/auth/SignInController.java` | Proof of the account in the half-finished sign-in; a recovery code now signs in | None: needs the accepted password, and the session number is renewed |
| `backend/src/main/java/com/wissen/product/auth/SignInService.java` | One message, one count, checks and counting under a row lock | None: every path checks the lock first |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | PBKDF2 replaces BCrypt | 1 |
| `frontend/src/App.tsx` | A 401 or sign-out empties stored data and opens the sign-in page | 2 |
| `frontend/src/api/client.ts` | Reports a 401 outside the sign-in steps | None: the server still decides |
| `frontend/src/components/Layout.tsx` | Asks who is signed in on each screen change and button click | None: follows a person's action, not a timer |
| `frontend/src/features/signin/RecoveryStep.tsx` | A recovery code signs in directly | None: the server decides |
| `frontend/src/features/signin/SignInPage.tsx` | Says that the sign-in has ended | None: a fixed text |

## Threats

### 1. Low: Stolen password hashes are cheaper to guess than they need to be
- Where: `backend/src/main/java/com/wissen/product/config/SecurityConfig.java`
- Line: `return Pbkdf2PasswordEncoder.defaultsForSpringSecurity_v5_8();`
- Kind: Fake identity
- How: Someone who gets a copy of the database guesses passwords offline. This setting uses 310,000 rounds of PBKDF2-SHA256, while current OWASP advice is 600,000.
- Fix: Raise the rounds to 600,000 and let the load test confirm the number of calculation places. Do it before real users exist, because the stored hash doesn't record the rounds, so a later change stops old passwords from working.
- Test: Given the new setting, when 10 people sign in at once, then 95% of steps take under 2 seconds and none gets 503.

### 2. Low: A sign-out without a connection fails without a word (old)
- Where: `frontend/src/App.tsx`
- Line: `await post("/api/sign-out");`
- Kind: See data
- How: A user on a shared computer presses "Sign out" while the connection is down. The call fails, the screen stays with its data and shows no message, so the next person may find them still signed in. The code did this before the change.
- Fix: When the call fails, show "Sign-out failed. Check your connection and try again."
- Test: Given no connection, when the user signs out, then the page says that it failed.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | No fix was agreed. `PasswordWork` limits what a flood of tries can occupy |
| 2 | No fix was agreed |
| 3 | Not part of this change (`who_name` is T-004) |
| 4 | Not part of this change (setup is T-009) |
| 5 | `Totp.accept(secret, code, clock.instant(), account.secondFactorLastStep())` under the row lock in `SignInService.java`; `SignInTest` enters a used code again and expects 401 |

## Handled well
- A refusal is thrown only after the commit, so the count and the lock stay.
- The lock is checked first under the row lock, at the password, code and recovery code steps.
- The half-finished sign-in ends when the password, the authenticator key or `sign_in_resets` changed.
- Password calculations run with no transaction or row lock held.
- Records that hold passwords or proof hide them when printed, and refusals log only the user's id.
