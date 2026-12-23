# 1. New files are kept in Amazon S3

Status: proposed

## Context
Files make up 14 GB of the 15 GB in the database, and a backup takes 25 minutes. With 60 new files a day, about 34 GB more would come in a year. REQ-1 says that a photo with 4 MB may add less than 10 KB to the database. REQ-4 says that the app must also run without the internet. The app already runs on AWS in Mumbai.

## Decision
On AWS, the document service saves each new file in a private S3 bucket in Mumbai. The database keeps one small row with the file's random name. Old files stay in the database, and the document service reads both places.

On a laptop and in tests, the setting `files.store=database` saves files in the local PostgreSQL. That code is needed for the old files anyway.

The bucket keeps removed versions for 7 days, because the database backup no longer covers new files.

## Alternatives considered
The costs are for 34 GB, after one year.

| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| **S3 (chosen)** | $0.90 | Files and rows are in two places and can get out of step | Chosen |
| A second PostgreSQL only for files | $19.78 (db.t4g.micro and 34 GB) | One more database to look after | The same tool as today, but the backup with files keeps growing, only in another place |
| A shared network drive (Amazon EFS) | Not in the price list | We have to set up the drive, its access rights and its backups | It would work, and a laptop could use a normal folder. But it brings more to set up, and has no advantage here |
| Leave the files in the database | $4.45 for storage | The backup gets slower every week | REQ-1 fails |

## Consequences
- Good: new files no longer make the database and its backup grow.
- Good: storage costs less than in the database.
- Good: laptops need no new tool and no cloud account.
- Bad: the database and the files no longer change in one transaction. A crash can leave a file in S3 without a row.
- Bad: a laptop doesn't use the same store as AWS. A mistake in the S3 code may only show up in its own tests or on AWS.
- Bad: if S3 can't be reached, new files can't be opened or uploaded.
- Bad: the backup stays at about 25 minutes, until someone moves the old files.
