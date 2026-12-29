# Data: Today's room bookings in Bench Tracker

Only Room Booking's database changes. Bench Tracker stores nothing new.

## Tables
### app_call (new, Room Booking)
| Column | Type | Rules |
| --- | --- | --- |
| id | bigint, counted by the database | Primary key |
| called_at | timestamptz | Required. Has an index |
| app | text | Required. The calling app's name, today only `benchtracker`, or `unknown` |
| result | text | Required. `answered`, `refused` or `failed` |

- The app's database login may read and add entries, not change or delete them.
- The function `delete_old_app_calls()` deletes entries where `called_at` is more than one year ago, and nothing else. It takes no input and runs with the owner's rights and a fixed search path. Only the app's login may run it. So the app still can't delete anything else.
- Whoever runs the apps reads the record with their own database access. There is no screen.
- `booking`, `room` and `app_user` don't change. The list reads them.

## Migration
1. `V7` in Room Booking (or the next free number) adds the empty table, its index, the rights and the function. The old version doesn't know them and keeps working, so both versions can run at the same time.

## Going back
The old version ignores the new table and function. Nothing has to be undone, and the entries stay. Bench Tracker's page then says "Today's bookings can't be loaded". While the old version runs, calls are not recorded and old entries are not deleted; the deletion catches up when the new version is back.

## Personal data
- **Shown in Bench Tracker:** booker's name and booking title, with room, start and end, to show who has which room, when and for what (P1). They pass through and are not stored there.
- **Call record:** time, app and result. It holds no person's name, title, key or network address.
- **Deletion (P5):** entries go after one year. It runs by itself, asks nobody and can't be undone in the app. A database backup is the only way back, for as long as backups are kept.
