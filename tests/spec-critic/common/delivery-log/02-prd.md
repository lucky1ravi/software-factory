# Message delivery log

## Goal
Platform administrators get a page with every email and SMS that PropertyOS sent, for all companies. When a company says that a resident never got a message, they can check it without reading residents' details for no good reason.

## Users
- Platform administrator: looks up messages, and gives a reason to see the full recipient and the subject of one message.
- Company administrator: reads in the company's own audit log who saw such details, when and why. Can't open the page.

## Requirements

### REQ-1: List every message
A platform administrator sees a list of every email and SMS of every company, each with the company's name, the time and the result.
- Source: 00-request.md, "a page with every message that PropertyOS sent, for all companies"
- Source: 00-answers.md, "The page lists every email and SMS of every company, with the company's name, the time and the result."
- Suggested: the result is "Sent", and changes to "Failed" as soon as a failure is reported, even after sending
- Suggested: newest first, 50 messages at a time
- Screen: yes
- REQ-1.a: Given company A sent an email at 10:00 and company B sent an SMS at 10:05, when a platform administrator opens the page, then both are listed with company name, time and result, and the SMS comes first.
- REQ-1.b: Given a message with the result "Sent", when a failure is reported for it later, then the same entry shows "Failed", and no second entry appears.
- REQ-1.c: Given a notification that went out only in the app because of the person's preferences, when the administrator opens the page, then it isn't listed.
- REQ-1.d: Given there are no entries yet, when the administrator opens the page, then the page says that there are no messages.
- REQ-1.e: Given 51 messages, when the administrator opens the page, then the newest 50 are shown, and the administrator can go on to the last one.
- REQ-1.f: Given the connection is lost, when the list can't be loaded, then the page says so, and doesn't say that there are no messages.

### REQ-2: Show why a message failed
A platform administrator sees the reason next to each failed message.
- Source: 00-answers.md, "If a message failed, the reason is shown."
- Suggested: if no reason was reported, the page shows "Reason unknown"
- Screen: yes
- REQ-2.a: Given an email that failed because the address doesn't exist, when the administrator looks at the list, then the entry shows "Failed" and that reason.
- REQ-2.b: Given a message that failed without a reported reason, when the administrator looks at the list, then the entry shows "Failed" and "Reason unknown".
- REQ-2.c: Given a reported reason that contains the recipient's full address, when the administrator looks at the list, then the address in the reason is masked too.

### REQ-3: Mask the recipient
The page shows the recipient of every message only in masked form, for example m•••@g•••.com.
- Source: 00-request.md, "our own people must not read residents' details without a good reason"
- Source: 00-answers.md, "The recipient is masked, for example m•••@g•••.com"
- Suggested: the recipient is an email address or a phone number, never a name, and a phone number shows only its last 2 digits
- Screen: yes
- REQ-3.a: Given an email to maria@gmail.com, when the administrator looks at the list, then the recipient reads m•••@g•••.com.
- REQ-3.b: Given an SMS to a number that ends in 47, when the administrator looks at the list, then only the digits 47 are readable.
- REQ-3.c: Given a masked entry, when someone inspects what the page received from PropertyOS, then the full address or number isn't in it.

### REQ-4: Hide the subject
The page hides the subject of every message, until an administrator gives a reason as in REQ-6.
- Source: 00-answers.md, "the subject is hidden"
- Screen: yes
- REQ-4.a: Given an email with the subject "Rent invoice for May", when the administrator looks at the list, then the subject isn't shown.
- REQ-4.b: Given a hidden subject, when someone inspects what the page received from PropertyOS, then the subject isn't in it.

### REQ-5: Never show the text
The page never shows the text of a message, to anyone, whether or not a reason was given.
- Source: 00-answers.md, "The text of a message is never shown, to anyone."
- Screen: yes
- REQ-5.a: Given any email or SMS, when the administrator looks at its entry, then the text isn't shown, and there is no way to ask for it.
- REQ-5.b: Given an administrator who gave a reason for a message, when its full recipient and subject appear, then its text is neither shown nor sent to the page.

### REQ-6: See the details of one message
A platform administrator who gives a reason sees the full recipient and the subject of that one message.
- Source: 00-answers.md, "To see the full recipient and the subject of one message, the administrator must give a reason."
- Suggested: any reason that isn't blank is accepted, and nobody has to approve it
- Suggested: the details stay visible until the administrator leaves or reloads the page, and after that a new reason is needed
- Screen: yes
- REQ-6.a: Given a masked email, when the administrator gives the reason "Company reports missing invoice", then the full address and the subject of that email appear, and all other entries stay masked.
- REQ-6.b: Given a masked message, when the administrator gives no reason or only spaces, then the details stay hidden, and the page asks for a reason.
- REQ-6.c: Given an SMS, when the administrator gives a reason, then the full phone number appears, and the page says that an SMS has no subject.
- REQ-6.d: Given details that are visible, when the administrator reloads the page, then they are hidden again.

### REQ-7: Record each look in the company's audit log
Each time an administrator sees the details of a message, the reason, who it was and when it was are written to the audit log of the company that the message belongs to, so that the company can see it.
- Source: 00-answers.md, "The reason, who it was and when it was are written to that company's own audit log, so that the company can see it."
- Suggested: the record also says which message it was, by its time and masked recipient
- Suggested: if the record can't be saved, the details stay hidden, and the page says so
- Screen: yes
- REQ-7.a: Given a message of company A, when an administrator gives a reason and sees the details, then company A's administrator finds the reason, the platform administrator's name, and the date and time in company A's audit log.
- REQ-7.b: Given that same look, when company B's administrator reads company B's audit log, then there is no record of it.
- REQ-7.c: Given the record can't be saved, when the administrator gives a reason, then the details stay hidden, and the page says that it didn't work.
- REQ-7.d: Given an administrator who sends the same reason twice by a double click, when the details appear, then the audit log has one record.
- REQ-7.e: Given a record of a look, when the company administrator reads it, then the record itself doesn't add the full recipient or the subject.

### REQ-8: Only platform administrators
Only platform administrators can open the page.
- Source: 00-answers.md, "Only platform administrators can open the page."
- Screen: yes
- REQ-8.a: Given a signed-in platform administrator, when they open the page, then they see the list.
- REQ-8.b: Given a signed-in company administrator, when they open the page's address directly, then they are refused and see no entries.
- REQ-8.c: Given someone who isn't signed in, when they open the page's address, then they see no entries.
- REQ-8.d: Given a resident who asks PropertyOS for the details of a message without using the page, when the request arrives, then it is refused.

### REQ-9: Search by company
A platform administrator can search the list by company.
- Source: 00-answers.md, "They can search by company"
- Suggested: a part of the company's name is enough, and capital letters don't matter
- Screen: yes
- REQ-9.a: Given messages of "Oak Homes" and "Lake Rentals", when the administrator searches for "oak", then only the messages of "Oak Homes" are listed.
- REQ-9.b: Given no company with "xyz" in its name, when the administrator searches for "xyz", then the page says that nothing was found.
- REQ-9.c: Given a search, when the administrator clears it, then the messages of all companies are listed again.

### REQ-10: Show only failed messages
A platform administrator can limit the list to the failed messages.
- Source: 00-answers.md, "show only the failed ones"
- Suggested: this works together with the search by company
- Screen: yes
- REQ-10.a: Given 3 failed and 5 other messages, when the administrator chooses to see only failed ones, then exactly the 3 failed ones are listed.
- REQ-10.b: Given a search for "Oak Homes", when the administrator chooses to see only failed ones, then only failed messages of "Oak Homes" are listed.
- REQ-10.c: Given no failed messages, when the administrator chooses to see only failed ones, then the page says that there are none.

### REQ-11: Keep entries for 90 days
PropertyOS keeps each entry for 90 days, and then deletes it.
- Source: 00-answers.md, "Entries are kept for 90 days."
- Suggested: the 90 days count from the time of the message, also for suspended companies, and the entry is gone at most 24 hours later
- Screen: no
- REQ-11.a: Given a message from 89 days ago, when the administrator looks for it, then it is listed.
- REQ-11.b: Given a message from 91 days ago, when the administrator looks for it, then it isn't listed, and its entry no longer exists.
- REQ-11.c: Given a deleted entry whose details an administrator saw earlier, when the company administrator reads the audit log, then the record of that look is still there.

### REQ-12: Say from which date there are entries
The page has no messages from before the launch, and says from which date it has entries.
- Source: 00-answers.md, "They aren't added. The page says from which date it has entries."
- Suggested: that date is the launch date, and from 90 days after the launch it is the date 90 days ago
- Screen: yes
- REQ-12.a: Given a launch 10 days ago, when the administrator opens the page, then it names the launch date as the start of the entries.
- REQ-12.b: Given a message that was sent the day before the launch, when the administrator looks for it, then it isn't listed.
- REQ-12.c: Given a launch 200 days ago, when the administrator opens the page, then it names the date 90 days ago.

### REQ-13: Work on computer and phone
A platform administrator can use the page on a computer and on a phone.
- Source: 00-answers.md, "Computer and phone."
- Screen: yes
- REQ-13.a: Given a computer, when the administrator searches, shows only failed messages and gives a reason, then all three work.
- REQ-13.b: Given a phone with a screen 375 pixels wide, when the administrator does the same, then all three work, and nobody has to scroll sideways to read an entry.

## Must stay the same
- Emails and SMS go out as today and follow each person's preferences, even if an entry can't be saved.
- Platform administrators still don't see a company's leases or payments. The only exception is what the subject of a message says after a reason was given.
- The audit log still records who changed what, the company administrator can still read it, and its records stay as long as they do today.
- Each company still sees only its own data.
- Residents still read their own messages in PropertyOS as today. "Never shown, to anyone" is about the new page.

## Out of scope
- Sending a message again.
- Exports.
- In-app notifications in the list.
- A page for companies. They see only the records in their own audit log.
- Messages that were sent before the launch.

## Later
- Search by date, or by the full email address or phone number that the company gives.
- A separate result "Delivered", when a delivery is confirmed.
- The type of message in the list, such as "Rent invoice".
- An alert when messages fail.
