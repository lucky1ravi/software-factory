# Design: Keep files out of the database

## In short
New documents and photos are saved in a private Amazon S3 bucket in Mumbai, and the database keeps only a small row for each file. The document service still takes every upload and gives out every file, so the checks and the audit log work as today. The old files stay in the database, so the backup stops growing because of files, but it **doesn't get shorter than about 25 minutes**. It adds about $0.90 a month after one year. What could go wrong most easily is the change-over: it needs two releases in the right order, or some files can't be opened for a while.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot 3.4 | Used today |
| Database | PostgreSQL 16 | Used today. Keeps the old files and one row for each file |
| New files on AWS | Amazon S3 in Mumbai | Keeps files outside the database and its backups |
| Files on a laptop and in tests | The PostgreSQL that already runs there | Works without the internet and needs nothing new |
| Set up and delivered with | Terraform and GitHub Actions | Used today |

## New in the stack
- Amazon S3: REQ-1 fails without it, because nothing in the app today can keep files outside the database (adr/1-keep-new-files-in-s3.md).
- AWS SDK for Java, only the S3 part: REQ-1 fails without it, because the document service needs it to save, read and delete files in S3 (adr/1-keep-new-files-in-s3.md).

## Parts
| Part | Today | After this |
| --- | --- | --- |
| Document service | Saves and reads files in the database | Saves new files in S3. Reads each file from the place where it is. Marks deleted files, and removes them for good after 30 days with a job each night |
| PostgreSQL | Holds all files | Holds the old files, and only a small row for each new one |
| S3 bucket | Doesn't exist | Holds the new files. No public access. Only the document service may read, write and delete |
| Terraform | Sets up the services and the database | Also sets up the bucket and the document service's right to use it |
| Docker Compose and tests | Run with a local database | The same. The setting `files.store=database` keeps files there |
| Restore script | Doesn't exist | An SQL script and a short guide, with which an administrator of the platform gets a deleted file back |

The gateway, the other services and the front end don't change, unless one of them reads the file table directly (see "Easy to get wrong").

## Main flow
```mermaid
sequenceDiagram
  participant Person
  participant Docs as Document service
  participant DB as PostgreSQL
  participant S3 as S3 bucket
  Person->>Docs: Upload a file
  Docs->>Docs: Check the rights, 20 MB and the photo, as today
  Docs->>S3: Save the file under a new random name
  Docs->>DB: Save the row with that name
  Docs-->>Person: "Uploaded"
  Person->>Docs: Open a file
  Docs->>DB: Check role and company, write the look into the audit log
  alt New file
    Docs->>S3: Read the file
  else Old file
    Docs->>DB: Read the file
  end
  Docs-->>Person: The file
```

Deleting a file sets `deleted_at` on its row. From then on, the app treats the file as gone. The restore script empties `deleted_at` again, if it's at most 30 days old, and writes this into the company's audit log.

The calls to upload, open and delete keep their addresses, rights and answers.

## API
None

## Easy to get wrong
- **The old version runs beside the new one:** it can't open a file that is in S3. So release 1 only learns to read S3 and to hide deleted files. Release 2 starts to save in S3 and to mark deleted files, and goes out only when release 1 runs everywhere. The steps are in `05-data-model.md`.
- **Going back too far:** after release 2, the way back ends at release 1. An older version can't open the new files and would show deleted ones again.
- **No links to S3:** the browser never gets an S3 address or the name in the bucket. Every file goes through the document service, which checks each time (adr/2-give-out-files-through-the-document-service.md).
- **A deleted file must be gone everywhere:** every query for lists, for opening and for counting leaves out rows with `deleted_at`. All services share one database, so search the other services for queries on the file table too.
- **Deleting around the document service:** if deleting a listing or a lease removes file rows directly or by a cascade in the database, the file can't be restored and stays in S3 for good. Such places must mark the row instead.
- **An upload that stops halfway:** save in S3 first, then the row. If the row fails, delete the file in S3 again. Each try uses a new random name, so a double click never overwrites a file. After a crash between the two steps, a file without a row can stay in S3; nobody can open it.
- **The nightly job stops halfway, or runs twice:** it locks one row at a time and skips locked rows. It deletes the file in S3 first, then the row. A second try does no harm, because deleting a missing file in S3 isn't an error.
- **S3 is slow or can't be reached:** set a time limit for calls to S3 and answer with an error, never with an empty file. Don't hold a database connection while a file goes to or comes from S3, or slow files block the whole service.
- **Memory:** pass files from S3 on in small pieces. Don't load up to 20 MB for each request into memory.
- **The wrong place on AWS:** `files.store` has no default value. The document service doesn't start without it, so files can't silently go into the production database again.
- **Laptops don't use S3:** test the S3 code against a small fake web server inside the tests, without the internet. After release 2, upload, open, delete and restore one test file on AWS.
- **A mistake in our own code:** the bucket keeps removed or overwritten versions for 7 more days, because files are no longer in the database backup. The document service has no right to delete those versions.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Growth of the database | Less than 10 KB for a photo with 4 MB | Upload 100 such photos with `files.store=s3`, and compare the size of the database before and after |
| Open a photo with 2 MB | 95% of calls in under 1 second, measured inside AWS | Load test with 20 people at once |
| Upload a photo with 4 MB | 95% of calls in under 2 seconds, measured inside AWS | Load test with 5 people at once |
| Large files | No memory error in the document service | 20 people open a file with 20 MB at once |

## What I assumed
- The code map doesn't name the table for files. I call it `stored_file`, with the file in the column `content`. The builder uses the real names.
- An "administrator of the platform" is one of the few people who run PropertyOS and can reach its database. No screen is asked for, so a script and a guide are enough.
- Deleting a file today removes its row for good. The 30 days also hold for old files, but only for files deleted after release 2 is out.
- Photos of live listings follow today's rules for who may see them.
- A new file has 1.6 MB on average, like today's files (14 GB in 9,000 files).
- The containers reach S3 without a paid NAT gateway. If there is one, Terraform also adds a gateway endpoint for S3, so that files don't go through it.

## Not needed now
- Moving the old files: out of scope. Without it, the database stays at about 15 GB.
- A copy of S3 on the laptop: the code that reads old files from the database stays anyway, so it can also save them there.
- CloudFront or a cache for photos: 90,000 looks a month are about 2 a minute on average.
- A queue: uploads are saved directly, and the document service itself can run one job a night.
- A screen or a call to restore files: this is rare, and the requirements ask for no screen.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | New files go to S3, and the database gets only a small row. A deleted file is only marked for 30 days, and the restore script brings it back |
| REQ-2 | The document service still checks role and company and writes the audit log each time. The bucket is private, and there are no links to it |
| REQ-3 | Old files stay where they are. If a row has no name in S3, the document service reads the file from the database as today |
| REQ-4 | With `files.store=database`, Docker Compose and the tests save files in the local PostgreSQL, without S3 |
