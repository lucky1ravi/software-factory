# Data: ask why a customer cancels

## Tables
### token_cancellation (new)
One row for each token that its own customer cancelled, with or without a reason.

| Column | Type | Rules |
| --- | --- | --- |
| token_id | same type as the token's id | Primary key. Points to the token, deleted with it (`ON DELETE CASCADE`) |
| cancelled_at | timestamptz | Required. Has an index, for today's counts |
| reason | varchar(20) | Empty means "No reason given". Otherwise one of the four reasons |
| note | varchar(200) | Empty when there is no note or only spaces |

The branch and organization come from the token. The app never updates or deletes a row itself.

### cancellation_log (new)
One row when a reason or a note is saved. It never holds their text.

| Column | Type | Rules |
| --- | --- | --- |
| id | bigint | Primary key, generated |
| account_id | same type as the account's id | Required. No foreign key |
| token_id | same type as the token's id | Required, unique. No foreign key, so the row stays when the token is deleted |
| saved_at | timestamptz | Required |

The app never updates or deletes these rows. So they outlast both one year and the token record.

## Migration
1. Create `token_cancellation`, the way the app changes its schema today. The old version doesn't know the table, so it keeps working. The database's own cascade also works if the old version deletes a token.
2. Create `cancellation_log`. The old version doesn't know it either.

No existing row changes, and nothing is filled in for older cancellations.

## Going back
The old version works with both new tables in place. Keep them. It records no reasons while it runs, so those cancellations are missing from the counts later.

## Personal data
- The reason and the note: kept as long as the token record, and deleted with it. Backups keep a copy until they expire.
- Who saved a reason or note, for which token, and when: kept without an end date. This goes against P5, see the design.
- To correct or erase on request, someone with database access changes or empties `reason` and `note` for that token. Erasing leaves the row, so the cancellation then counts as "No reason given".
