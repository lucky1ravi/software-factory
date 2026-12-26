# Security review: T-005, edit a user and keep at least one active admin

## In short
The change is safe to take in: the new edit call is for admins only, stays inside the company, checks the acting admin again under a lock, and ends sign-ins when a role or email changes. Two Low points are left, and nobody has to act on them now. This comes from reading the code; no test or app was run.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/account/AccountRepository.java` | Locks the active admins, saves edits, and deactivation now ends sign-ins for good | None: fixed SQL with parameters, limited to the company by the database |
| `backend/src/main/java/com/wissen/product/account/TeamController.java` | New call `PATCH /api/team/{id}` for name, email and role | None: admin only by `/api/team/**`, company and actor come from the sign-in, only three fields are read |
| `backend/src/main/java/com/wissen/product/account/TeamService.java` | Edit, last-admin rule, and the acting admin checked on every user change | 1, 2 |
| `frontend/src/App.tsx` | New screen `team/:id`, shown to admins only | None: the server enforces the right |
| `frontend/src/api/client.ts` | `PATCH` sent the same way as `POST`, with the protection against forged requests | None: same headers as before |
| `frontend/src/features/team/EditUserPage.tsx` | Edit form that sends only changed fields | None: names are shown as text, and the data is what admins already see |
| `frontend/src/features/team/MemberList.tsx` | A link to edit each user | None: the address holds only the user's id |

## Threats

### 1. Low: An admin's change to their own name or email is logged under the new one
- Where: `backend/src/main/java/com/wissen/product/account/TeamService.java`
- Line: `History.Who admin = who(actor);`
- Kind: Deny an action
- How: An admin changes their own name or email. `edit` reads who is acting after it has saved the change, so the entry for that change names them by the new values. The old values and the record stand in the same entry, so a careful reader can still tell who it was.
- Fix: In `edit`, call `who(actor)` before `accounts.edit(...)`.
- Test: Given an admin, when they change their own name, then "who" in that entry holds the old name.

### 2. Low: A password link sent to the old email still works after the email is changed
- Where: `backend/src/main/java/com/wissen/product/account/TeamService.java`
- Line: `accounts.edit(user, newEmail, newName, newRole,`
- Kind: Fake identity
- How: Someone who reads the old mailbox asks for a password link, and the admin then changes the email. The link stays good for the rest of its 30 minutes, because the edit does not remove it. This can't happen now: password reset by email stays off in this product.
- Fix: None now. If email reset is ever switched on, remove the user's open links when the email changes.
- Test: None.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change (no fix was agreed for now) |
| 2 | Not part of this change (no fix was agreed for now) |
| 3 | `asWho()` in `Account.java` gives name and email, and `checkName(name)` in `TeamService.edit` also refuses "System" when editing. See Threat 1 above for self-edits |
| 4 | Not part of this change (setup is a later task) |
| 5 | Not part of this change; `checkCode` in `SignInService.java` still passes `account.secondFactorLastStep()`, read under the lock |

## Handled well
- Every user change first locks the active admins in id order and checks that the acting admin is still one of them (`lockAdmins`).
- A change of role or email, and a deactivation, add to `sign_in_resets` in the same transaction, so old and half-finished sign-ins stay ended.
- The user is read with their row locked and inside the company's scope, so another company's user answers 404.
- `Changes.toString()` leaves out the name and email.
