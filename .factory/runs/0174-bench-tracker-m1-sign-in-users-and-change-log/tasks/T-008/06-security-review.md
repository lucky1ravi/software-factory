# Security review: temporary password and authenticator reset (T-008)

## In short
I found no new hole in this change. Both calls are for admins only, stay inside the admin's company, refuse the admin's own account, end the user's sign-ins (half-finished ones too) and write the log entry in the same transaction. I read the code but ran no build or test.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/account/AccountRepository.java` | The one reset is split in two: a new password, or removal of the authenticator. Neither touches the wrong-try count or a lock | None: both add to `sign_in_resets`, and row-level company scope still applies |
| `backend/src/main/java/com/wissen/product/account/TeamController.java` | `reset-sign-in` is replaced by `temporary-password` and `reset-authenticator`; the user list says whether an authenticator is set up | None: under `/api/team/**`, which needs ADMIN; the company comes from the sign-in; the password record hides its value when printed |
| `backend/src/main/java/com/wissen/product/account/TeamService.java` | The rules of the two calls: own account refused, acting admin checked again under lock, user row locked, log entry written | None: the password is checked and hashed before the transaction; recovery codes go with the authenticator |
| `frontend/src/api/types.ts` | The user has a new field, `authenticatorSetUp` | None: a yes or no that only admins get, no key |
| `frontend/src/features/team/EditUserPage.tsx` | Shows the two new sections | None: hiding them for one's own account is only for display, and the server refuses it too |
| `frontend/src/features/team/MemberList.tsx` | The old reset is taken out of the list | None: removes a way in from the screen |
| `frontend/src/features/team/ResetAuthenticator.tsx` | Asks first, then calls the reset | None: sent with the protection against forged requests; the name is shown as plain text |
| `frontend/src/features/team/ResetSignIn.tsx` | Deleted | None: no code still calls the old address |
| `frontend/src/features/team/TemporaryPassword.tsx` | A form for the temporary password | None: a password field, sent in the request body; the form is emptied after success, and sign-out clears the stored request |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change: no fix was agreed. The new password call takes its calculation place before the transaction (`passwords.encode(temporary)` in `TeamService.java`) |
| 2 | Not part of this change: no fix was agreed. A running lock is left as it is, as REQ-7 asks |
| 3 | Kept: both new entries take who from `asWho()` in `Account.java`, which gives name and email |
| 4 | Not part of this change (setup, T-009) |
| 5 | Kept: `step > lastStep` in `Totp.java`. A temporary password keeps the last step, and it is set back only when the key is removed |

## Handled well
- A temporary password keeps the authenticator, so the password alone opens no account that has one.
- A half-finished sign-in compares `sign_in_resets`, the password hash and the authenticator key, so both new actions end it.
- Every change to users first checks, under lock, that the person acting is still an active admin.
- The slow password calculation runs before the transaction, so no row is locked while it runs.
