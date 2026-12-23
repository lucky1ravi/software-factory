# Data: choose a new password by yourself

The code map doesn't name the tables. "account" stands for the table that holds the email address and the password today.

## Tables
### account (changed)
| Column | Type | Rules |
| --- | --- | --- |
| login_version | integer | Empty counts as 0. Goes up by 1 at each reset with a link. A normal password change doesn't touch it |

Each login remembers the number that the account had when the password was checked. A login without a number counts as 0.

### password_reset_link (new)
| Column | Type | Rules |
| --- | --- | --- |
| id | bigint | Primary key, given by the database |
| account_id | same type as the account's key | Required. Points to the account, and is deleted with it by the database |
| token_hash | varchar(64) | Required and unique. SHA-256 of the secret in the link, never the secret itself |
| requested_at | timestamptz | Required. When the person asked, not when the email went out |
| ended_at | timestamptz | Empty while the link is open. Set when it's used, replaced, or when the account is deactivated |
| notice_state | varchar(8) | Empty until the link is used. Then `DUE`, and `DONE` when the notices were sent or their failure was recorded |

Index on `account_id, requested_at`, to count the links of the last 60 minutes.

A link works when `ended_at` is empty, less than 60 minutes have passed since `requested_at`, and the account is active.

The work at midnight deletes links that were requested more than 24 hours ago, except those with `DUE`.

### password_reset_sender (new)
| Column | Type | Rules |
| --- | --- | --- |
| sender | varchar(45) | Primary key. The network address, or for IPv6 its first half |
| window_start | timestamptz | Required. The first request of the current 10 minutes |
| requests | integer | Required. From 1 to the limit, which is 30 by default |

It's locked while a request is counted, so that all copies of the app share one exact count. Rows older than 10 minutes are deleted at the next request for a link, and by the work at midnight.

## Migration
Only one copy of the app can run at a time. So stop the old version, then start the new one, as at every update. Use the way in which the app changes its tables today.

1. Add the empty column `login_version` to the account table. The old version ignores it, and can still add accounts because the column may be empty. Nobody is logged out by it, because an empty number and a login without a number both count as 0.
2. Add the empty table `password_reset_link` with its index. The old version doesn't know it. It can still delete accounts, because the database deletes the links with them.
3. Add the empty table `password_reset_sender`. The old version doesn't know it, and it points to no other table.

## Going back
The old version works with the new column and the new tables. Leave them in place. Passwords that were changed stay changed. Empty `password_reset_sender`, because the old version never deletes its network addresses.

Three things are missing after going back:
- Nobody can use a link, also not one that was just sent.
- Notices that are still `DUE` aren't sent until the new version runs again.
- The old version doesn't check the login number. If the app uses signed login tokens, a device that was logged out by a reset could get in again until its token expires. In that case, change the signing key while going back. Everyone then logs in again. With sessions in the app's memory, the restart ends them anyway.

## Personal data
- Which account asked for a link, when, and whether it was used. It's deleted after about 1 to 2 days, or with the account.
- The log of failed emails has the account's number, the time and the reason. It has no link and no password. Whoever runs the app decides how long logs are kept. 30 days is enough for this.
- The mail server gets the address and name of the owner. For staff, it also gets the admin's address and the staff member's name.
- Addresses without an active account are neither saved nor logged.
- The network address of someone who asks for a link is saved in the database, to limit requests. It's deleted after 10 minutes at the next request for a link, or at the latest at midnight. So it's kept for up to about a day, and database backups may keep it longer. It isn't logged.
