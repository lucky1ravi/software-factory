# Security review: T-009, set up the two admins and sample users

## In short
The change is safe: I found no threat in it. The setup command opens no port, gives nobody a password from the code, repeats no part of the supplied passwords in its messages, and changes nothing once any company exists. I read the code only; I did not run it or its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/Application.java` | The argument `setup` runs a one-time command with the web port off, and reads `SETUP_PASSWORDS` as plain text | None: only whoever can start the app with arguments can run it |
| `backend/src/main/java/com/wissen/product/setup/SampleUsers.java` | Creates the company and 8 users with hashed temporary passwords, in one locked transaction | None: passwords are checked, all differ, must be replaced at first sign-in and are not logged |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change (no fix agreed) |
| 2 | Not part of this change (no fix agreed) |
| 3 | Not part of this change; setup writes its entries as System, with a null actor |
| 4 | `if (!used.add(password))` in `SampleUsers.java` refuses a repeated password, and `SetupRefusedTest.twoUsersCannotHaveTheSamePassword` covers it. The sign-in of both admins right after setup is in the `before_release` list of `08-tasks.yaml` |
| 5 | Not part of this change |

## Handled well
- `parse` drops the JSON reader's message and cause, and an unknown name in the input is never repeated.
- The advisory lock is taken before `has_any_company()`, in the same transaction, so two setup runs can't both create users.
- New users keep the database default `must_change_password = true`, so every supplied password is temporary.
- `--server.port=-1` keeps the setup process from answering requests.
