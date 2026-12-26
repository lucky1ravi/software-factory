# Data: Bench Tracker M1, sign-in, users and change log

The starter's code was not there to read. `account` and `history` stand for its tables of people and of history lines; the names in the code stay. Columns that the starter already has, such as the password hash, the count of wrong tries, the end of a lock, the authenticator key and the recovery codes, are kept and not listed. If one of the columns or rules below is there already, the migration leaves it out.

## Tables
### account (changed)
| Column | Type | Rules |
| --- | --- | --- |
| role | as today | Also allows `RECRUITER` and `DELIVERY_MANAGER`. `MEMBER` stays allowed in the table only, so that the starter's test rows stay valid; no call gives it |
| name | as today | Required, at most 100 characters |
| email | as today | Required, at most 254 characters, saved in small letters. Unique index on `lower(email)`, deactivated users included |

The app's database login may not delete rows here.

### history (changed)
| Column | Type | Rules |
| --- | --- | --- |
| who (the starter's column with the user's id) | as today | May now be empty: that means System |
| who_name | text | Name at the time of the change, or "System" |
| kind | text | Kind of record, such as `USER`. No fixed list in the database, so later modules can add kinds |
| record_id | same type as the ids of `account` | Which record |
| record_name | text | Name of the record at the time, after the change |
| field | text | What changed, such as "Role" |
| old_value | text | Empty when there was none. Never a password, a hash, a key or a recovery code |
| new_value | text | As above |

- One row for each changed field. The time is the starter's column, set by the database in UTC.
- The new columns may be empty in the table, for the starter's older lines. `History` requires `who_name`, `kind`, `record_id`, `record_name` and `field` for each new line.
- If the starter requires a text column for what happened, `History` fills it with the same text as `field`.
- Newest first means by time, then by id, so that lines of the same moment keep one order across pages.
- The app's database login may only read and add rows. The starter's `company_id` and its `own_company` policy stay on both tables.

## Migration
All steps go in one new file, `V4__users_and_change_log.sql`, or the next free number. No earlier version of Bench Tracker has been released, so no older version runs while this one starts. The steps would allow it all the same:

1. Allow the two new roles in `account`. The starter's version goes on writing its own two roles, which stay valid.
2. Add the length rules for name and email and the unique index on `lower(email)`. The starter's version signs people in by email, so it needs one person per email as well. If two rows differ only in capitals, the step stops and changes nothing.
3. Add the new empty columns to `history`, and allow an empty "who". The starter's version ignores new columns and always fills "who".
4. Take away the app login's right to delete or empty `account`, and to change, delete or empty `history`. The starter's version does neither: it switches people off, and it only adds history lines.

The migration changes and deletes no rows. Made-up rows for it go into `backend/src/test/resources/db/sample/V4.sql`. The 8 sample users come from the setup command, not from the migration, because their passwords must not be in the code.

## Going back
There is no earlier release to go back to, so a fault in the first release is corrected with a new version. If someone put the bare starter on this database, no data would be lost. But it doesn't know the roles recruiter and delivery manager, so those people couldn't use it, and its history would not show old and new values.

## Personal data
- Name, work email, role and whether the user is active. Nobody can delete a user, so this stays as long as the app exists. In this app it's all made up.
- The change log holds names and old and new work emails, and also stays as long as the app exists. Only the admin sees it.
- Password and recovery codes are stored as hashes only. The authenticator key must be readable by the app to check codes; it stays protected as in the starter and is never shown again after setup.
- CSV files leave the app's control once they are downloaded. Downloads are not logged, as decided.
- Before any real person's data is used, rules for deleting it are needed. The product plan says so too.
