# Security review: T-007, reactivate users and download the user list

## In short
I found no threat in this change. Both new calls are for admins only and take the company from the signed-in person. Reactivation changes nothing but the status, so a running lock stays and earlier sign-ins stay ended. I read the code but did not run the app or any test.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/account/AccountRepository.java` | A new update that sets a user to active, and no other column | None: runs inside the company's scope, after the user's row is locked |
| `backend/src/main/java/com/wissen/product/account/TeamController.java` | New calls `GET /api/team/csv` and `POST /api/team/{id}/reactivate` | None: both fall under the admin-only rule for `/api/team/**`, and the file holds no password data |
| `backend/src/main/java/com/wissen/product/account/TeamService.java` | Reactivates a user and writes the change log in the same transaction | None: checks that the acting admin is still active; a second call logs nothing |
| `frontend/src/features/team/EditUserPage.tsx` | Shows the new access section | None: the server decides who may reactivate |
| `frontend/src/features/team/Reactivate.tsx` | A button that calls reactivate | None: the name is shown as plain text, and the call goes through the client that sends the anti-forgery value |
| `frontend/src/features/team/TeamPage.tsx` | Shows the download button | None: only layout |
| `frontend/src/features/team/UserListDownload.tsx` | Downloads the user list | None: fixed address and file name |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |
| 3 | Not changed here; reactivation logs through `who(actor)`, which gives name and email (`name + " (" + email + ")"` in `Account.java`) |
| 4 | Not part of this change (setup is task T-009) |
| 5 | Not changed here; `second_factor_last_step` is still kept, and reactivation does not reset it |

## Handled well
- `UPDATE users SET active = true` leaves the lock, the count of wrong tries and `sign_in_resets` as they are.
- Deactivation adds one to `sign_in_resets`, so a sign-in from before it, half-finished ones too, does not come back after reactivation.
- `lockAdmins(actor)` refuses an admin who has just lost the right, before anything changes.
- `CsvDownload` is the one place that writes CSV, and the user list uses it, so formula cells are made harmless.
- The user list file is built from an explicit list of four columns, not from the whole `Account`.
