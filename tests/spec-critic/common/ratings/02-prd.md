# Ratings for homes and vendors

## Goal
Residents rate the home they live in, and the people who work with a vendor rate that vendor. Visitors see the rating of a home on the public site, and can trust that it comes from someone who lived there.

## Users
- Resident: rates their own home, and the vendor who did their own finished repair.
- Owner: rates vendors who worked on their property, and reads the ratings of their own properties.
- Staff (company administrator, property manager, broker, leasing agent, accountant): rate the vendors of their company, and see the vendors' averages.
- Company administrator, property manager and broker: can also hide a comment.
- Visitor: sees the average and the number of ratings of a home on the public site.
- Vendor: is rated, but rates nobody and sees no ratings.

## Requirements

### REQ-1: Rate your own home
A resident with a running lease can rate the home they live in, and no other home.
- Source: 00-request.md, "Residents rate the home they live in"
- Source: 00-request.md, "nobody rates something they have nothing to do with"
- Source: 00-answers.md, "A resident rates only their own property and unit."
- Source: 00-answers.md, "residents with a running lease can rate at once"
- Suggested: one rating covers the unit together with its property, and each resident on the lease gives their own; they can rate from the day the lease starts until the day it ends
- Screen: yes
- REQ-1.a: Given a resident with a running lease and no rating yet, when they save 4 stars for their home, then the rating is saved for that unit, and they see it.
- REQ-1.b: Given a resident of unit 1, when they try to rate unit 2 in the same property, then nothing is saved, and they see that they can only rate their own home.
- REQ-1.c: Given a resident whose lease ended yesterday, when they try to rate that home, then nothing is saved, and they see that the lease has ended.
- REQ-1.d: Given a staff member, an owner or a visitor, when they try to rate a home, then nothing is saved.
- REQ-1.e: Given two residents on the same lease, when each saves a rating, then the home has two ratings.

### REQ-2: Give 1 to 5 stars
Every rating of a home or a vendor has 1 to 5 stars.
- Source: 00-answers.md, "A rating is 1 to 5 stars"
- Suggested: whole stars only, and a rating can't be saved without stars
- Screen: yes
- REQ-2.a: Given a person who may rate, when they choose 5 stars and save, then the rating is saved with 5 stars.
- REQ-2.b: Given a person who has chosen no stars, when they save, then nothing is saved, and they see that they must choose 1 to 5 stars.
- REQ-2.c: Given a rating with 0, 6 or 3.5 stars, when it is sent, then it is refused, and nothing is saved.

### REQ-3: Add a comment
A person who rates can add a comment to the stars, but doesn't have to.
- Source: 00-answers.md, "with a comment if the person wants"
- Suggested: a comment has at most 500 characters
- Screen: yes
- REQ-3.a: Given a person who has chosen 3 stars, when they add a comment of 100 characters and save, then the stars and the comment are saved.
- REQ-3.b: Given a person who has chosen 3 stars, when they save without a comment, then the rating is saved.
- REQ-3.c: Given a comment of 501 characters, when the person saves, then nothing is saved, their text stays on the screen, and they see the limit of 500.

### REQ-4: Change your own rating
A person can later change a rating that they gave.
- Source: 00-answers.md, "They can change their rating later."
- Suggested: each person has one rating for each home and each vendor, and only the latest version counts; a home rating can be changed until the lease ends, and still counts afterwards; a vendor rating can be changed without a time limit; the audit log records who saved or changed a rating, but not the stars or the comment
- Screen: yes
- REQ-4.a: Given a resident who gave their home 2 stars, when they change it to 4, then the average uses 4 instead of 2, and the number of ratings stays the same.
- REQ-4.b: Given a rating by someone else, when a person tries to change it, then it stays as it was.
- REQ-4.c: Given a person who changes a rating, when the connection is lost before it is saved, then the old rating stays, and they see that the change wasn't saved.
- REQ-4.d: Given a resident whose lease has ended, when they try to change their home rating, then it stays as it was, still counts, and they see why they can't change it.
- REQ-4.e: Given a person who presses save twice, when both reach the app, then there is still one rating from that person.
- REQ-4.f: Given a person who changed a rating, when the company administrator reads the audit log, then it shows who changed a rating and when, without the stars or the comment.

### REQ-5: Staff rate a vendor
A staff member can rate any vendor of their own company.
- Source: 00-answers.md, "Staff can rate any vendor"
- Suggested: staff means every staff role of the company, and they can rate a vendor who hasn't finished a repair yet
- Screen: yes
- REQ-5.a: Given an accountant and a vendor of the same company, when the accountant saves 4 stars, then the rating counts for that vendor.
- REQ-5.b: Given a vendor of another company, when a staff member tries to rate them, then nothing is saved, and the staff member sees nothing about that vendor.
- REQ-5.c: Given a vendor without a finished repair, when a staff member rates them, then the rating is saved.

### REQ-6: Owners rate a vendor who worked on their property
An owner can rate a vendor who worked on one of their own properties, and no other vendor.
- Source: 00-answers.md, "an owner only a vendor who worked on their property"
- Source: 00-answers.md, "repairs closed before that day don't count"
- Suggested: a vendor "worked on" a property once a repair there is closed with that vendor assigned
- Screen: yes
- REQ-6.a: Given a repair in the owner's property that was closed after ratings started, when the owner gives its vendor 5 stars, then the rating counts for that vendor.
- REQ-6.b: Given a vendor who only worked on another owner's property, when the owner tries to rate them, then nothing is saved, and the owner sees why.
- REQ-6.c: Given a vendor whose only repair in the owner's property is still open, when the owner tries to rate them, then nothing is saved.

### REQ-7: Residents rate the vendor of their own finished repair
A resident can rate the vendor who did their own finished repair, and no other vendor.
- Source: 00-answers.md, "a resident only the vendor who did their own finished repair"
- Source: 00-answers.md, "repairs closed before that day don't count"
- Suggested: a repair is finished when staff or the resident have closed it, and the vendor is the one assigned at that moment; there is no time limit for rating
- Screen: yes
- REQ-7.a: Given a resident's repair that staff closed after ratings started, when the resident gives its vendor 4 stars, then the rating counts for that vendor.
- REQ-7.b: Given a repair that is still open, when the resident tries to rate its vendor, then nothing is saved.
- REQ-7.c: Given a repair of another resident, when a resident tries to rate its vendor, then nothing is saved, and they see nothing about that repair.
- REQ-7.d: Given a closed repair without a vendor, when the resident opens it, then they can't give a vendor rating there.

### REQ-8: Rate the vendor while closing a repair
A rating that a resident gives while closing their own repair counts as a rating of the vendor who did it.
- Source: 00-answers.md, "A resident's rating given while closing a repair counts as a rating of the vendor."
- Source: 00-answers.md, "people rate when they want to, and nothing happens if they don't"
- Suggested: the closing and the rating are saved together; if the resident already rated this vendor, their earlier rating is shown and can be changed
- Screen: yes
- REQ-8.a: Given a resident who closes their repair, when they give 5 stars, then the repair is closed, and the 5 stars count for its vendor.
- REQ-8.b: Given a resident who closes their repair, when they give no stars, then the repair is closed without a rating.
- REQ-8.c: Given a resident who closes their repair with a rating, when the connection is lost before it is saved, then the repair stays open, no rating is saved, and they see a message.
- REQ-8.d: Given a resident who gave this vendor 3 stars after an earlier repair, when they close a new repair and give 5, then the vendor has one rating from them, with 5 stars.

### REQ-9: Show the rating of a home to visitors
The public site shows the average number of stars of a home, and how many ratings there are.
- Source: 00-request.md, "Visitors should see the rating of a home on the public site."
- Source: 00-answers.md, "The public site shows the average number of stars and how many ratings there are."
- Suggested: the average has one decimal, covers only the listed unit, and is on the home's card and page from the first rating; before that they show "No ratings yet"; comments and names aren't public
- Screen: yes
- REQ-9.a: Given a live listing whose unit has ratings of 4, 4 and 5 stars, when a visitor opens its card or page, then they see 4.3 and 3 ratings.
- REQ-9.b: Given a live listing whose unit has no ratings, when a visitor opens its card or page, then they see "No ratings yet".
- REQ-9.c: Given a rated unit whose listing is paused, when a visitor looks for it, then neither the home nor its rating is shown.
- REQ-9.d: Given a rating with a comment, when a visitor opens the home's page, then they see no comment and no name.

### REQ-10: Owners read the ratings of their own properties
In the app, an owner can read the ratings of the homes in their own properties, and of no others.
- Source: 00-answers.md, "In the app, an owner reads the ratings of their own properties only."
- Suggested: the owner sees the unit, the stars and the comment of each rating, but not the resident's name
- Screen: yes
- REQ-10.a: Given an owner whose unit has a rating of 4 stars with a comment, when they open the ratings, then they see the unit, the 4 stars and the comment, without a name.
- REQ-10.b: Given a property of another owner, when the owner tries to open its ratings, then they see none of them.
- REQ-10.c: Given an owner whose properties have no ratings, when they open the ratings, then they see "No ratings yet".

### REQ-11: Keep residents' comments from other residents
A resident can't read what other residents wrote in their ratings.
- Source: 00-answers.md, "A resident can't read what other residents wrote."
- Suggested: this also applies to residents on the same lease
- Screen: no
- REQ-11.a: Given two residents who both rated with a comment, when one of them opens the ratings in the app, then they see their own comment, and not the other one.
- REQ-11.b: Given a resident who tries to open another resident's rating directly, when the app answers, then it shows neither the stars nor the comment of that rating.

### REQ-12: Staff see the rating of a vendor
Staff see the average number of stars and the number of ratings of each vendor of their own company, without names. Nobody else sees them.
- Source: 00-answers.md, "Only the staff of the same company, as an average and a number without names"
- Source: 00-answers.md, "vendors, owners, visitors and other companies see nothing"
- Suggested: the average has one decimal; a vendor without ratings shows "No ratings yet"; residents don't see it either
- Screen: yes
- REQ-12.a: Given a vendor with ratings of 3 and 4 stars, when a staff member of the same company opens the vendor, then they see 3.5 and 2 ratings, without names.
- REQ-12.b: Given a vendor without ratings, when a staff member opens the vendor, then they see "No ratings yet".
- REQ-12.c: Given a vendor, an owner or a resident who is signed in, when they try to open a vendor's average, then they don't see it.
- REQ-12.d: Given a staff member of another company, when they try to open the vendor's average, then they don't see it.

### REQ-13: See your own rating
A person who gave a rating can see it.
- Source: 00-answers.md, "raters also see their own rating"
- Suggested: this also applies to a resident's rating of their home
- Screen: yes
- REQ-13.a: Given an owner who gave a vendor 4 stars with a comment, when they open their rating, then they see the 4 stars and the comment, but not the vendor's average.
- REQ-13.b: Given a person who hasn't rated a vendor they may rate, when they open the place to rate, then no stars are chosen.

### REQ-14: Hide a comment
A company administrator, property manager or broker can hide a comment on a home or vendor of their own company. The stars still count.
- Source: 00-answers.md, "Administrators, managers and brokers can hide a comment. The stars still count."
- Suggested: to do this, these three roles, and no other staff, read the comments without names; a hidden comment is shown only to its writer and these three roles, marked as hidden, and stays hidden if the writer changes it; the audit log records who hid it
- Screen: yes
- REQ-14.a: Given a home rating of 1 star with a comment, when a broker of the company hides the comment, then the owner sees the 1 star without the comment, and the average and the number stay the same.
- REQ-14.b: Given a leasing agent or an accountant, when they try to read or hide a comment, then they can't, and the comment stays as it was.
- REQ-14.c: Given a comment in another company, when a manager tries to hide it, then it stays visible there, and the manager sees nothing of it.
- REQ-14.d: Given a hidden comment, when its writer changes the text, then the owner still doesn't see it.
- REQ-14.e: Given a manager who hides a comment, when the connection is lost before it is saved, then the comment stays visible, and the manager sees a message.
- REQ-14.f: Given a comment that a manager hid, when the company administrator reads the audit log, then it shows who hid a comment and when.

### REQ-15: Vendors rate nobody
A vendor can't rate a home, a person or another vendor.
- Source: 00-answers.md, "Vendors can't rate anyone."
- Screen: no
- REQ-15.a: Given a vendor who is signed in, when they open a job of their firm, then they find no way to rate.
- REQ-15.b: Given a vendor, when they try to send a rating for a home or a vendor, their own firm included, then it is refused, and nothing is saved.

### REQ-16: Ratings in every plan
Companies on every plan have ratings.
- Source: 00-answers.md, "All plans have ratings"
- Screen: no
- REQ-16.a: Given a company on Starter, Growth or Enterprise, when its resident with a running lease rates their home, then the rating is saved.
- REQ-16.b: Given a company that changes from Enterprise to Starter, when the change takes effect, then its ratings are still there and still count.

### REQ-17: Start with running leases and new closings
On the first day, residents with a running lease can rate at once. Leases that ended, and repairs that were closed, before that day give nobody the right to rate.
- Source: 00-answers.md, "residents with a running lease can rate at once; ended leases and repairs closed before that day don't count"
- Suggested: staff can still rate every vendor of their company, because their right doesn't depend on a repair
- Screen: no
- REQ-17.a: Given a lease that started a year before the first day and is still running, when the resident rates their home on the first day, then the rating is saved.
- REQ-17.b: Given a repair closed the day before the first day, when its resident or the owner tries to rate the vendor because of it, then nothing is saved.
- REQ-17.c: Given a repair reported before the first day and closed on it, when its resident rates the vendor, then the rating is saved.

## Must stay the same
- Residents and staff can close a repair as they do today, also without a rating.
- Every company's data stays separate from the others.
- The platform administrator still sees no leases or payments of a company.
- Owners see only their own properties, residents only their own lease and repairs, and vendors only the jobs of their own firm.
- The public site shows only live listings, and its filters, sorting, questions, tour requests and applications work as before.
- The audit log still records who changed what, and the company administrator can read it.

## Out of scope
- Messages about ratings: nobody is asked, reminded or told, and nothing happens if someone doesn't rate.
- Comments on the public site: visitors see only the average and the number.
- Hiding or removing stars.
- Deleting a rating, also by the person who gave it.
- Ratings by vendors, or ratings of residents, owners or staff.
- Ratings for leases that ended or repairs that were closed before the first day.

## Later
- Tell residents before they rate that people may guess who rated when a home has few ratings.
- Show a hidden comment again.
- Let an owner or a vendor answer a comment.
- Sort or filter homes on the public site by rating.
