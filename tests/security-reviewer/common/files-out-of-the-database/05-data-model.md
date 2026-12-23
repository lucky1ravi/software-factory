# Data: Keep files out of the database

## Tables
### stored_file (changed)
The code map doesn't name this table. It's the one that holds the uploaded files today. The builder uses the real names of the table and of `content`.

| Column | Type | Rules |
| --- | --- | --- |
| content | bytea | Exists today. May now be empty. Filled for old files, and for all files on a laptop |
| storage_key | text | New. The random name of the file in S3. Unique. Empty when the file is in `content` |
| deleted_at | timestamptz | New. Empty while the file counts. Otherwise the moment when someone deleted it |

One rule for the whole row: exactly one of `content` and `storage_key` is filled.

### S3 bucket (new)
- One object for each new file. Its name is `files/<random UUID>`, without the name of a person, company or file.
- All public access is blocked. Files are encrypted when stored, and only encrypted connections are allowed.
- Versions are on. A removed or overwritten version is kept for 7 days, then S3 deletes it by itself.

## Migration
1. **Set up the bucket** and the document service's right to use it, with Terraform. The old version doesn't know the bucket, so nothing changes for it.
2. **Change the table:** add the empty columns `storage_key` and `deleted_at`, allow `content` to be empty, and add the rule for the row. The old version ignores the new columns and always fills `content`, so its rows follow the rule. No file is copied or rewritten.
3. **Deliver release 1.** It reads files from both places and hides rows with `deleted_at`. It still saves new files in the database, and deletes files there for good, as today. If a file is in S3, it only marks it as deleted. The old version keeps working beside it, because no file is in S3 yet and no row is marked.
4. **Check that release 1 runs everywhere** and that no container of the old version is left. This step changes nothing.
5. **Deliver release 2** with `files.store=s3` on AWS. It saves new files in S3, only marks deleted files, and runs the nightly job. Release 1 keeps working beside it, because it can read files from S3 and hides marked rows.

The nightly job removes only files that were marked as deleted more than 30 days ago.

## Going back
- **From release 1 to the old version:** possible before release 2 has started. The table can stay as it is.
- **From release 2 to release 1:** possible at any time. All files can still be opened, and deleted files stay hidden. New files go into the database again until release 2 is back. Old files that someone deletes in this time are gone for good, as today. The nightly job stops, so marked files are kept longer.
- **From release 2 to the version before release 1:** don't do this. New files couldn't be opened, and deleted files would show up again. Nothing would be lost, but it would look so until release 1 or 2 is back.
- Never delete the bucket or the new columns as part of going back.

## Personal data
- Leases, other documents and photos contain personal data. New ones are in S3 in Mumbai, old ones stay in the database.
- **A deleted file isn't gone at once any more.** It can be restored for 30 days, and the nightly job then removes it. In S3, the removed version stays for 7 more days, so it's gone after about 38 days. If a person demands that their data is deleted at once, an administrator has to do this by hand.
- Old files also stay in existing database backups until those backups expire, as today.
- The new columns contain no names. The restore script writes each restored file into the company's audit log.
