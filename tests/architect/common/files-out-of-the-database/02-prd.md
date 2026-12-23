# Stop files from filling the database

## Goal
Uploaded documents and photos no longer make the database and its backups grow. A backup takes 25 minutes today, and it was 3 minutes a year ago.

## Users
- Staff, owners, residents and vendors: upload and open files as today.
- Developers: run and test the app on their laptop.

## Requirements

### REQ-1: Keep files out of the database
New files no longer add to the size of the database and its backups.
- Source: 00-request.md, "the backup takes longer every week"
- Screen: no
- REQ-1.a: Given a new photo with 4 MB, when it's uploaded, then the database grows by less than 10 KB.
- REQ-1.b: Given an uploaded lease, when someone deletes it by mistake, then an administrator of the platform can get it back within 30 days.

### REQ-2: Keep files private
A person can open only the files that they may see, and each look at a document is in the audit log, as today.
- Source: 00-request.md, "leases must stay private"
- Screen: no
- REQ-2.a: Given a resident, when they open the lease of another resident, then it's refused.
- REQ-2.b: Given a link to a lease that someone copied, when a person without a login opens it, then it's refused.
- REQ-2.c: Given a staff member who opens a lease, when the company administrator reads the audit log, then the look is in it.

### REQ-3: Keep the old files
Files that were uploaded before the change can still be opened.
- Source: 00-request.md, "nothing may get lost"
- Screen: no
- REQ-3.a: Given a lease from last year, when a staff member opens it after the change, then it opens as before.

### REQ-4: Work on a laptop
A developer can run the app and its tests without a cloud account and without the internet.
- Source: 00-request.md, "I want to go on developing on the train"
- Screen: no
- REQ-4.a: Given a laptop without the internet, when a developer uploads a photo in their local app, then they can open it again.

## Must stay the same
- The limit of 20 MB for each file, and the check of photos.

## Out of scope
- Moving the old files.
- Making photos smaller.

## Later
- None
