# Ask why a customer cancels

## Goal
Customers can say why they cancel a token. Organization admins see today's cancellations for each reason, so they can see whether long waits are driving people away.

## Users
- Customer: cancels their own token and may give a reason and a note.
- Organization admin (the "branch manager"): sees the counts for each branch of their organization.
- Staff: cancel as today, and see no reasons, notes or counts from this change.

## Requirements

### REQ-1: Ask for a reason
When a customer cancels their own token on a phone or computer, they are asked why and can pick one of "Waited too long", "Plans changed", "Booked by mistake" or "Other". The reason is optional. The customer can also close the question and keep the token.
- Source: 00-request.md, "ask why: "Waited too long", "Plans changed", "Booked by mistake" or "Other""
- Source: 00-answers.md, "They can cancel without one, counted as "No reason given". They can also close the question and keep the token."
- Source: 00-answers.md, "on a phone or computer"
- Source: 00-answers.md, "Customers can cancel at the same moments as today."
- Suggested: if the token can no longer be cancelled when the customer confirms, nothing is saved and the page says why
- Screen: yes
- REQ-1.a: Given a customer with a token that can be cancelled today, when they cancel it and pick "Plans changed", then the token is cancelled with that reason.
- REQ-1.b: Given the question is open, when the customer confirms the cancellation without picking a reason, then the token is cancelled and counted as "No reason given".
- REQ-1.c: Given the question is open, when the customer closes it, then the token keeps its place and no reason or note is saved.
- REQ-1.d: Given the connection is lost, when the customer confirms, then the page says the cancellation did not go through, and after reconnecting it shows the token's real state.
- REQ-1.e: Given the token stopped being cancellable while the question was open, when the customer confirms, then no reason or note is saved and the page says why.

### REQ-2: Add a note
The customer can add a note of at most 200 characters when cancelling, with any reason or none.
- Source: 00-request.md, "with an optional short note"
- Source: 00-answers.md, "A note, at most 200 characters, is allowed with any reason or none."
- Suggested: a note made only of spaces counts as no note
- Screen: yes
- REQ-2.a: Given the question is open with no reason picked, when the customer enters a note of 200 characters and confirms, then the token is cancelled and the note is saved.
- REQ-2.b: Given a note of 201 characters, when it is submitted, then it is refused, the limit of 200 is shown, and the token is not cancelled.
- REQ-2.c: Given a note made only of spaces, when the customer confirms, then the token is cancelled with no note.

### REQ-3: Tell the customer before they answer
The question shows this text: "Optional. Your reason and note are saved with this token to help improve waiting times, and kept as long as the token record. The organization's admins see only how many cancellations each reason had, not your note. To withdraw consent, see, correct or erase them, or complain, contact the organization. Don't write health or other private details." The reason and note rest on the customer's consent (P2, P3). P3 is not fully met: consent is given in the app but withdrawn only by contacting the organization, which is not as easy. A person must accept this gap or change it before real customers use the feature.
- Source: 00-answers.md, "Optional. Your reason and note are saved with this token to help improve waiting times, and kept as long as the token record."
- Source: 00-answers.md, "To withdraw consent, see, correct or erase them, or complain, contact the organization. Don't write health or other private details."
- Source: 00-answers.md, "the admin sees only the counts, no list of notes"
- Suggested: the sentence about admins reads "The organization's admins see only how many cancellations each reason had, not your note."
- Screen: yes
- REQ-3.a: Given a customer cancelling a token, when the question opens, then the whole text is visible before they confirm.
- REQ-3.b: Given a phone screen 360 pixels wide, when the question opens, then the whole text can be read without scrolling sideways.

### REQ-4: Keep reason and note with the token
The reason and the note are saved with the cancelled token. The new personal data is (P1): the reason, to count cancellations; the note, because the customer may add one; and the record of who saved a reason or note (account, token and time, see REQ-5), to show who saved it (P6).
- Source: 00-answers.md, "Keep the note with the token."
- Source: 00-answers.md, "Your reason and note are saved with this token"
- Suggested: the reason and note are encrypted while sent and while stored (P6)
- Screen: no
- REQ-4.a: Given a customer cancels with a reason and a note, when the stored token record is checked, then it holds exactly that reason and note.
- REQ-4.b: Given the same cancellation is sent twice, when the second one arrives, then the token keeps the first reason and note and is counted once.
- REQ-4.c: Given an installation that real customers use, when a reason and note are sent without encryption, then they are not accepted.
- REQ-4.d: Given an installation that real customers use, when its stored data and backups are checked, then reason and note are encrypted at rest.

### REQ-5: No changes after cancelling
Nobody can change or remove a reason or a note in the app after the token is cancelled. This covers in-app actions only: correcting or erasing them on a person's request, done outside the app, stays possible (P4).
- Source: 00-answers.md, "Can a reason or note be changed after cancelling? (suggested: No, by nobody.)"
- Source: 00-answers.md, "The organization's admin answers, outside the app, within 30 days."
- Source: 00-answers.md, "To withdraw consent, see, correct or erase them, or complain, contact the organization."
- Suggested: the app records who saved a reason or note, and when, and keeps that record as long as the token record and never less than one year (P5, P6)
- Screen: no
- REQ-5.a: Given a token cancelled with a reason, when its customer tries to send another reason or note, then it is refused and the first one stays.
- REQ-5.b: Given a cancelled token, when an admin or staff member tries in the app to change or remove its reason or note, then it is refused.
- REQ-5.c: Given a customer cancels with a reason or note, when the record of who saved it is checked, then it names that account, the token and the time, without repeating the note's text.
- REQ-5.d: Given a refused attempt to change a reason or note, when that record is checked, then no change is recorded as made.
- REQ-5.e: Given an entry in that record that is 364 days old, when it is looked for, then it is still there.
- REQ-5.f: Given a customer's request to correct or erase a reason or note, when it is carried out outside the app, then the stored data allows the change.
- REQ-5.g: Given a token record that still exists 2 years after the cancellation, when the entry for it is looked for, then it is still there.
- REQ-5.h: Given a token record deleted 100 days after the cancellation, when the entry for it is looked for, then it is still there.

### REQ-6: Notes are not shown
The app shows no note to admins or staff, and has no list of notes.
- Source: 00-answers.md, "the admin sees only the counts, no list of notes"
- Suggested: no outside service, including any AI service, receives the reason or the note (P9)
- Screen: yes
- REQ-6.a: Given a token cancelled with a note today, when an admin opens any admin screen, then the note appears nowhere.
- REQ-6.b: Given the same token, when a staff member or an admin asks the app for that token's data directly, then the answer holds no note.
- REQ-6.c: Given a token cancelled with a note, when a customer of another account asks for that token's data, then the request is refused.
- REQ-6.d: Given a cancellation with a reason and note, when the app's outgoing calls are checked, then neither is in any call to an outside service.
- REQ-6.e: Given the waiting-time service is in use or unreachable, when a customer cancels, then the service receives no reason or note.

### REQ-7: Today's counts for each branch
The admin dashboard shows, for each branch of the admin's organization separately, today's number of cancellations for each of the four reasons and for "No reason given". Today is the day in the branch's local time.
- Source: 00-request.md, "The admin's daily figures should show how many tokens were cancelled for each reason today"
- Source: 00-answers.md, "The admin dashboard shows the counts for each branch separately, for all branches of their organization."
- Source: 00-answers.md, "A number for each of the four reasons and for "No reason given", for cancellations made today in the branch's local time, with 0 where there are none."
- Suggested: the figures are up to date each time the dashboard is opened or reloaded
- Screen: yes
- REQ-7.a: Given a branch with 2 "Waited too long" and 1 reasonless customer cancellation today, when the admin opens the dashboard, then that branch shows 2, 1 under "No reason given", and 0 for the other three.
- REQ-7.b: Given a branch with no cancellations today, when the admin opens the dashboard, then it shows all five counts as 0.
- REQ-7.c: Given a cancellation at 23:59 branch time yesterday, when the admin opens the dashboard today, then it is not counted.
- REQ-7.d: Given two organizations, when an admin of one opens the dashboard or asks for the other's counts directly, then none of the other's figures are returned.

### REQ-8: Only admins see the counts
The counts by reason are available only to admins of the organization.
- Source: 00-answers.md, "the admin sees only the counts"
- Source: 00-answers.md, "for all branches of their organization"
- Screen: yes
- REQ-8.a: Given an admin of the organization, when they open the dashboard, then the counts are shown.
- REQ-8.b: Given a staff member, a customer or a person who is not signed in, when they ask for the counts, then the request is refused.

### REQ-9: Which cancellations are counted
Only tokens that customers cancel themselves are counted, including tokens from an appointment check-in. Staff cancellations, midnight cancellations and appointments cancelled before check-in are not.
- Source: 00-answers.md, "Only tokens the customer cancels themselves, on a phone or computer, including tokens from an appointment check-in. Not staff cancellations, midnight cancellations or appointments cancelled before check-in."
- Suggested: cancellations made before this change goes live are not counted
- Screen: no
- REQ-9.a: Given a token from an appointment check-in, when its customer cancels it, then they are asked why and it is counted.
- REQ-9.b: Given a token cancelled by staff or at midnight, when the counts are shown, then none of the five counts includes it.
- REQ-9.c: Given an appointment that is not checked in, when the customer cancels it, then no reason is asked and no count changes.

### REQ-10: Keep as long as the token record
The reason and note are kept as long as the token record they belong to, and are deleted when it is deleted (P5). This covers the passing of time: correcting or erasing them on a person's request, done outside the app, stays possible (P4).
- Source: 00-answers.md, "As long as the token record they belong to."
- Source: 00-answers.md, "To withdraw consent, see, correct or erase them, or complain, contact the organization."
- Screen: no
- REQ-10.a: Given a token record that still exists and no request to correct or erase, when any time has passed since the cancellation, then its reason and note are still there.
- REQ-10.b: Given a token record with a reason and note, when that record is deleted, then no copy of either stays with it in the app's data.

## Must stay the same
- Cancelling by staff: no question, and the same result as today.
- Midnight cancellations and cancelling an appointment before check-in work as today.
- Customers can cancel at the same moments as today.
- A cancelled token leaves the queue and others move up as today.
- Walk-in customers need no account and are not asked.
- The existing dashboard charts and advice and the customer ratings work as today.
- Tests and examples use invented people only (P10).

## Out of scope
- A list of notes, or any other way to read notes in the app.
- A new branch manager role.
- Past days, percentages, waiting times and export of the counts.
- Changing or removing a reason or note in the app after cancelling. Correction or erasure on request, outside the app, stays possible.
- Screens to see, correct or erase this data or withdraw consent. The organization's admin answers such requests outside the app within 30 days (P4). This falls short of P3: consent is given in the app, but withdrawing it takes contacting the organization. A person must accept this gap or change it before real customers use the feature.
- A new deletion date or deletion job for token records: reason and note follow the token record (P5).
- A procedure for data leaks (P7): this request does not change it.
- Age checks (P8): no age is collected.

## Later
- Let customers see their own reason and note.

## Changes
- REQ-11: removed, because industry.md can't be a requirement's source. The duty (P6, record of changes) is now a suggested rule in REQ-5, checked by REQ-5.c to REQ-5.e. The number is not used again.
- Review 1 (REQ-5, REQ-10): both now say they cover in-app actions and the passing of time, and that correction or erasure on request, outside the app, stays possible. REQ-5.b and REQ-10.a are narrowed, REQ-5.f is new, and "Out of scope" says the same.
- Review 2 (REQ-3, "Out of scope"): both now state that P3 is not fully met and that a person must accept or change this before real customers use it. No screen is added.
- Review 3 (REQ-4, REQ-5): the record of who saved is listed as personal data with its purpose. It is suggested to keep it as long as the token record and never less than one year, checked by REQ-5.g and REQ-5.h.
- Review 4 (REQ-1): left as it is, because this hand-back asked for points 1 to 3 only.
- REQ-12: removed for the same reason. The duty (P6, encryption) is now a suggested rule in REQ-4, checked by REQ-4.c and REQ-4.d. The number is not used again.
- REQ-13: removed for the same reason. The duty (P9, outside and AI services) is now a suggested rule in REQ-6, checked by REQ-6.d and REQ-6.e. The number is not used again.
