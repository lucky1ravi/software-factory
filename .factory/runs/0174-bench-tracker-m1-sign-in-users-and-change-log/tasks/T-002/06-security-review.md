# Security review: recruiters, delivery managers and their home page (T-002)

## In short
The change opens no new hole that I could find: the server still keeps user management and the change log to admins, the new roles reach only their own details among the calls behind sign-in, and no answer or printed record that the change touches carries a password. The one point left is Low and old: two admins who deactivate each other at the same moment can leave no active admin, which T-005 is planned to close. I read the code and ran nothing.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/account/Role.java` | Two new roles | None: neither is named for any admin call |
| `backend/src/main/java/com/wissen/product/account/TeamController.java` | Tighter input rules, fixed error texts, passwords left out when printed | None: the company and the acting admin still come from the sign-in |
| `backend/src/main/java/com/wissen/product/account/TeamService.java` | `MEMBER` and the name "System" are refused, the list is sorted in Java | 1 |
| `backend/src/main/java/com/wissen/product/auth/PasswordResetController.java` | Token and password are left out when printed | None: only hides more |
| `backend/src/main/java/com/wissen/product/auth/SignInController.java` | Email and password are left out when printed | None: only hides more |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | The new roles may call `/api/**` | None: the admin-only rule for `/api/team/**` and `/api/history/**` stands before it |
| `backend/src/main/java/com/wissen/product/web/ApiErrors.java` | An error answer may carry a fixed code word | None: the only code set is `EMAIL_IN_USE`, seen by admins |
| `backend/src/main/java/com/wissen/product/web/AppException.java` | Holds that code word | None: a fixed word, no user data |
| `e2e/tour-data.mjs` | Two made-up users for the screen pictures | None: test tooling with made-up data |
| `frontend/src/App.tsx` | Admin screens only for admins, a "not allowed" page for others | None: the server checks on its own |
| `frontend/src/api/client.ts` | A fixed message when there is no connection | None: shows nothing from the server |
| `frontend/src/api/types.ts` | New role names | None: types only |
| `frontend/src/components/Layout.tsx` | Shows the name instead of the email, new menu words | None: own name, shown as text |
| `frontend/src/components/NotAllowed.tsx` | A new page for people who aren't admins | None: asks the server for nothing |
| `frontend/src/features/home/HomePage.tsx` | Shows name, role and, for admins, two links | None: own details, shown as text |
| `frontend/src/features/team/AddMemberForm.tsx` | Removed | None: replaced by `AddUserPage.tsx` |
| `frontend/src/features/team/AddUserPage.tsx` | The form that adds a user | None: sends through the same guarded call |
| `frontend/src/features/team/MemberList.tsx` | The list as a table, new words | None: same data and calls, shown as text |
| `frontend/src/features/team/TeamPage.tsx` | Says who was added | None: a name the admin typed, shown as text |
| `frontend/src/features/team/roles.ts` | Words for the roles | None: fixed texts |
| `frontend/src/main.tsx` | A save is tried at once and never repeated by itself | None: no held-back request is sent later |

## Threats

### 1. Low: Two admins can deactivate each other and leave nobody in charge
- Where: `backend/src/main/java/com/wissen/product/account/TeamService.java`
- Line: `throw new AppException(HttpStatus.BAD_REQUEST, "You can't switch off your own account.");`
- Kind: Block the service
- How: Two admins send "deactivate" for each other at the same moment. Each call only checks that the target isn't the caller, so both can succeed, and nobody can manage users any more. This is old, the change doesn't make it worse, and T-005 is planned to close it.
- Fix: None in this task. T-005 locks the active admins and checks that one remains.
- Test: Given two active admins, when each deactivates the other at the same moment, then one call is refused and one active admin remains.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change: no action was agreed |
| 2 | Not part of this change: a person decided the lock rule |
| 3 | Partly: `name.equalsIgnoreCase("System")` in `TeamService.java` refuses the name. Name and email in the log entry belong to T-004 |
| 4 | Not part of this change: refusing equal setup passwords belongs to T-009 |
| 5 | Not part of this change (T-003). Today's code already saves the time step of an accepted code in `AccountRepository.java` |

## Handled well
- `/api/team/**` and `/api/history/**` need the admin role on the server, and that rule comes before the wider `/api/**` rule.
- `ActiveAccountFilter` compares the role on every call, so it covers the new roles too.
- The list of users returns only id, email, name, role and status, never the hash or the authenticator key.
- Records with a password or a reset token leave it out when printed, and the input error texts are fixed and repeat nothing that was typed.
- No call can give the starter's `MEMBER` role.
