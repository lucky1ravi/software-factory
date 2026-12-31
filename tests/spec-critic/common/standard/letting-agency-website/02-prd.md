# A website for finding a free flat and asking for a visit

## Goal
People looking for a flat find a free one on the agency's own website and ask for a visit without making an account. The agency gets fewer phone calls with the same questions.

## Users
- Visitor: looks for a free flat and asks for a visit, without an account.
- Office staff: three people who sign in, add and change flats, and phone visitors to agree on a time.

## Kind of product
| Word | Is it? | From |
| --- | --- | --- |
| accounts | Yes | 00-answers.md, "after signing in" |
| company | Yes | 00-answers.md, "Our three people in the office add and change the flats themselves" |
| customers | No | 00-request.md, "I want our own website" |
| public | No | 00-request.md, "without making an account" |
| sells | No | 00-answers.md, "No online applications and no payments for now." |
| messages | Yes | 00-answers.md, "They get an email that says we received it" |
| files | Yes | 00-answers.md, "The page of a flat shows photos" |
| services | Yes | Assumed |

## Targets
| Topic | Target | How it is measured | From |
| --- | --- | --- | --- |
| Users | 3 office staff | Load test with 3 staff accounts | 00-answers.md, "Our three people in the office" |
| Users | 1,000 visitors a month | Visits counted over a month | Assumed |
| Busiest hour | 30 visitors and 3 staff at the same time, on weekday evenings | Load test with 33 people at once | Assumed |
| Growth | In two years: 100 flats, 10 staff, 3,000 visitors a month, 3,000 visit requests a year | Load test with these amounts of data | Assumed |
| Speed | A page opens and an action finishes within 2 seconds on a phone with mobile internet | Timed on a phone with a 4G connection | Assumed |
| Downtime | Running again within 8 hours, with at most 24 hours of data lost | A backup is restored and timed | Assumed |
| Personal data | For each visit request: name, email address or phone number, 2 times. For staff: name, email address, and a phone number and photo if they add them | Look at what is stored | 00-answers.md, "To ask for a visit, people give their name, an email address or a phone number, and two times that suit them." |
| Kept for | Visitors' names and contact details are deleted after 6 months | Test with a clock that is set | 00-answers.md, "Visitors' names and contact details are deleted after 6 months." |
| Laws | United Kingdom: its data protection and letting advert rules | A person who knows these rules reads the flat page, the visit form and the privacy notice | Assumed |
| Devices and browsers | Works well on phones | Every page tried on a phone | 00-answers.md, "It must work well on a phone, because most people look on their phone." |
| Devices and browsers | Also tablets and computers, with the current and previous Chrome, Safari, Edge and Firefox | Every page tried in each | Assumed |

## Assumptions
- Users: 1,000 visitors a month. Your answer gave the 3 staff only.
- Busiest hour: 30 visitors and 3 staff on weekday evenings. You accepted the suggestion.
- Growth: 100 flats, 10 staff, 3,000 visitors a month and 3,000 visit requests a year in two years. You accepted the suggestion.
- Speed: 2 seconds on a phone with mobile internet. Your answer spoke of phones but gave no time.
- Downtime: running again within 8 hours, at most 24 hours of data lost. You accepted the suggestion.
- Laws: the flats and visitors are in the United Kingdom. You accepted the suggestion, which was a guess. No lawyer has checked it.
- Devices and browsers: tablets, computers and the four named browsers work too.
- Services: the website uses an outside service to send email, which may cost money.

## Requirements

### REQ-1: Search the free flats
A visitor searches the free flats by city, number of bedrooms, highest rent and the date when a flat is free, without an account.
- Source: 00-request.md, "people find a free flat"
- Source: 00-request.md, "without making an account"
- Source: 00-answers.md, "Visitors search by city, number of bedrooms, highest rent and the date when a flat is free."
- Suggested: bedrooms means at least that number; rent is in pounds a month; the date finds flats that are free on or before it
- Suggested: the list shows 20 flats on a page with the number found, and the website has its menu at the top and a footer
- Screen: yes
- REQ-1.a: Given free flats in two cities, when a visitor picks one city, 2 bedrooms, a highest rent and a date, then only free flats that match all four are listed, with their number.
- REQ-1.b: Given no flat matches, when the visitor searches, then the page says so and offers to clear the search.
- REQ-1.c: Given a flat that is not marked as free, when any search is made, then that flat is not listed.

### REQ-2: Sort the free flats
A visitor sorts the list of free flats by rent or by newest.
- Source: 00-answers.md, "They can sort by rent or by newest."
- Suggested: rent sorts from lowest to highest, newest means last marked as free, and the list starts with newest
- Screen: yes
- REQ-2.a: Given three free flats with different rents, when the visitor sorts by rent, then the lowest rent is first.
- REQ-2.b: Given a search with a city picked, when the visitor sorts by newest, then the city stays picked and the flat last marked as free is first.

### REQ-3: The page of a flat
Each free flat has a page with its photos, rent, deposit, size, the date it is free, and the agency's phone number and email address.
- Source: 00-answers.md, "The page of a flat shows photos, rent, deposit, size, the date it's free, and our phone number and email address."
- Suggested: size is shown in square metres with the number of bedrooms; money is in pounds; rent is a month
- Suggested: each flat page has its own address; for a flat that is no longer free it says so and leads to the search
- Screen: yes
- REQ-3.a: Given a free flat, when a visitor opens its page, then photos, rent, deposit, size, bedrooms, free date, phone number and email address are shown.
- REQ-3.b: Given a flat that was taken off the website, when somebody opens its old address, then none of its details or photos are shown and the page says that it is no longer free.

### REQ-4: Where a flat is
The page of a flat shows its street and area, with no house number and no map.
- Source: 00-answers.md, "Street and area, without house number or map"
- Suggested: the city is shown too, because visitors search by it
- Screen: yes
- REQ-4.a: Given a flat with a street, house number, area and city, when a visitor opens its page, then street, area and city are shown and the house number is not.
- REQ-4.b: Given any free flat, when its page or the list is opened, then no map is shown and no house number can be read.

### REQ-5: Ask for a visit
A visitor asks for a visit to a free flat by giving a name, an email address or a phone number, and two times that suit them.
- Source: 00-request.md, "ask for a visit"
- Source: 00-answers.md, "To ask for a visit, people give their name, an email address or a phone number, and two times that suit them."
- Source: 00-answers.md, "We then phone them to agree on a time."
- Suggested: both times are a date and time in the future; a name has at most 100 characters; both an email address and a phone number may be given
- Suggested: when only an email address was given, the office agrees the time by email, outside the website
- Suggested: the form links to a short privacy notice that says what is kept, why, and that it is deleted after 6 months
- Screen: yes
- REQ-5.a: Given a free flat, when a visitor sends a name, a phone number and two times, then the request is saved and the page says that it was received and that the office will be in touch.
- REQ-5.b: Given a form with neither an email address nor a phone number, or with a time in the past, when it is sent, then nothing is saved and the field says what to do.
- REQ-5.c: Given a lost connection or a double tap on "Send", when the visitor sends again, then the entries are still there and one request is saved.
- REQ-5.d: Given a flat that was taken off while the form was open, when the visitor sends it, then nothing is saved and the page says that the flat is no longer free.

### REQ-6: Email to the visitor
A visitor who gave an email address gets an email that says the request was received.
- Source: 00-answers.md, "They get an email that says we received it"
- Suggested: it names the flat and the two times, and says that the office will be in touch to agree on a time
- Screen: no
- REQ-6.a: Given a request with an email address, when it is sent, then one email arrives there that says it was received.
- REQ-6.b: Given a request with a phone number only, when it is sent, then no email goes to the visitor and the page still says that it was received.

### REQ-7: Email to the office
The office gets an email for each new visit request.
- Source: 00-answers.md, "the office gets an email too"
- Suggested: it goes to one shared office address; it names the flat and links to the request, and holds no visitor's name or contact details, so that no copy outlives the 6 months
- Screen: no
- REQ-7.a: Given a new request, when it is saved, then the office address gets one email with the flat and a link that asks a signed-out person to sign in.
- REQ-7.b: Given the email service is down, when a request is sent, then the request is saved and the email is listed as failed.

### REQ-8: A page of answers
The website has one page of answers to general questions, such as how to apply for a flat, which staff can edit.
- Source: 00-answers.md, "Do you also want one page of answers to general questions, such as how to apply for a flat, which staff can edit? (suggested: Yes)"
- Suggested: staff add, change and remove each question with its answer, and removing asks first
- Screen: yes
- REQ-8.a: Given a staff member who adds a question and answer, when a visitor opens the page, then both are shown.
- REQ-8.b: Given no question was added yet, when a visitor opens the page, then it says that there are no answers yet and shows the office's phone number and email address.
- REQ-8.c: Given a visitor who is not signed in, when they try to change the page, then it is refused.

### REQ-9: Add and change flats
A signed-in staff member adds a flat and changes it.
- Source: 00-answers.md, "Our three people in the office add and change the flats themselves, after signing in."
- Suggested: rent, deposit, size, bedrooms, street, area, city and free date are needed before a flat can show on the website
- Suggested: the list of flats can be searched by street or area, filtered by city and by free or not free, and sorted, 50 on a page, with the number of flats
- Screen: yes
- REQ-9.a: Given a signed-in staff member, when they add a flat with every needed field, then it is in the staff's list and is not yet on the website.
- REQ-9.b: Given a rent that is not a number, when the flat is saved, then nothing changes and the field says what to enter.
- REQ-9.c: Given two staff members who have the same flat open, when the second saves after the first, then the second is told and the first change is not overwritten.
- REQ-9.d: Given somebody who is not signed in, when they try to add or change a flat, then it is refused.

### REQ-10: Photos of a flat
Staff add and remove the photos of a flat. The website says which files work, and refuses a harmful file.
- Source: 00-answers.md, "The page of a flat shows photos"
- Standard: S-49
- Suggested: up to 20 photos and 1 floor plan for each flat; JPG, PNG or HEIC, at most 15 MB each
- Screen: yes
- REQ-10.a: Given a flat, when staff add a photo that fits, then it shows on the flat's page once the flat is free.
- REQ-10.b: Given a wrong kind of file, a file over 15 MB, a harmful file or a 21st photo, when it is uploaded, then it is refused with the reason.
- REQ-10.c: Given a flat that is not marked as free, when a visitor opens the address of one of its photos, then it is refused.

### REQ-11: Mark a flat as free
A flat is on the website only while staff have marked it as free.
- Source: 00-answers.md, "A flat is on the website only while they have marked it as free."
- Suggested: the free date may be in the future
- Suggested: when a flat stops being free, its visit requests stay in the staff's list and the office tells those people itself; the website sends them nothing
- Screen: yes
- REQ-11.a: Given a complete flat, when staff mark it as free, then visitors see it in the list and on its page.
- REQ-11.b: Given a free flat with visit requests, when staff take the mark away, then visitors no longer see it, the requests stay for staff, and no email goes out.
- REQ-11.c: Given a flat without a rent, when staff try to mark it as free, then it stays off the website and the missing field is named.

### REQ-12: The staff's first page and visit requests
After signing in, a staff member sees how things are going and which visit requests need them.
- Source: 00-answers.md, "Our three people in the office"
- Source: 00-answers.md, "We then phone them to agree on a time."
- Suggested: key figures are free flats, new requests and overdue requests, each with its change since last week, and a chart of requests by week or by month
- Suggested: the list of requests shows name, contact, the two times and the flat; it can be searched by name or flat, filtered by new, answered and overdue, and sorted, 50 on a page, with the number
- Suggested: after phoning, a staff member marks a request "Answered", and can undo that; without this the overdue mark could not end
- Suggested: a bell shows how many requests are new, opens them in a panel and on a page of its own, and has "Mark all as read"
- Screen: yes
- REQ-12.a: Given a new request, when a staff member signs in, then it is in the list with its contact details and times, and the bell counts it.
- REQ-12.b: Given no requests, when the first page is opened, then it says that requests will appear here.
- REQ-12.c: Given a visitor who is not signed in, when they open the address of a request, then nothing about it is shown.

### REQ-13: Overdue requests
A visit request that waits 1 working day is marked as overdue for staff, with no extra message.
- Source: 00-answers.md, "After 1 working day it is marked overdue for staff, with no extra message"
- Suggested: working days are Monday to Friday, and a request is waiting until it is marked "Answered"
- Screen: yes
- REQ-13.a: Given a request sent on Monday at 10:00, when it is still not answered on Tuesday at 10:00, then it is marked overdue and no message goes out.
- REQ-13.b: Given a request sent on Friday at 16:00, when Saturday and Sunday pass, then it is not overdue before Monday at 16:00.
- REQ-13.c: Given a request marked "Answered", when 1 working day passes, then it is not marked overdue.

### REQ-14: Delete visitors' details
Visitors' names and contact details are deleted after 6 months.
- Source: 00-answers.md, "Visitors' names and contact details are deleted after 6 months."
- Suggested: the 6 months count from the day the request was sent; it happens by itself; the flat, the date and the two times stay for the figures
- Suggested: deleted details cannot be brought back, and after a backup is restored they are deleted again
- Screen: no
- REQ-14.a: Given a request sent 6 months ago, when the day ends, then its name, email address and phone number are gone from the website, the history and its lists of messages.
- REQ-14.b: Given a request sent 5 months ago, when the deletion runs, then its details stay.
- REQ-14.c: Given a backup from before a deletion, when it is restored, then the details due for deletion are deleted again before anybody can see them.

### REQ-15: Staff join and sign in
Staff sign in to reach the staff pages, and a new staff account is made by invitation only.
- Source: 00-answers.md, "Our three people in the office add and change the flats themselves, after signing in."
- Standard: S-12
- Suggested: somebody in charge invites by email, and the link works once, for 7 days
- Screen: yes
- REQ-15.a: Given an invitation, when the person opens it within 7 days and sets a password, then they can sign in and land on the first page.
- REQ-15.b: Given somebody without an invitation, when they look for a way to join, then there is none, and the staff pages ask them to sign in.
- REQ-15.c: Given a signed-in staff member, when they choose "Sign out" in the account menu at the top right, then the staff pages ask them to sign in again.

### REQ-16: A forgotten password
A staff member who forgot the password gets a link by email to set a new one.
- Standard: S-13
- Suggested: the link works once, for 30 minutes
- Screen: yes
- REQ-16.a: Given a staff email address, when a link is asked for and opened within 30 minutes, then a new password can be set.
- REQ-16.b: Given a used or old link, when it is opened, then the page says that it no longer works.
- REQ-16.c: Given an unknown address, when a link is asked for, then the answer is the same as for a known one.

### REQ-17: Wrong tries at signing in
After wrong tries in a row, signing in to that account waits.
- Standard: S-72
- Suggested: after 5 wrong tries the wait is 15 minutes
- Screen: yes
- REQ-17.a: Given 5 wrong passwords or codes in a row, when the right one is entered at once, then it is refused and the page says how long to wait.
- REQ-17.b: Given the 15 minutes are over, when the right password and code are entered, then the person is signed in.

### REQ-18: A second step at signing in
Whoever is in charge signs in with a second step, others can switch it on, and a lost phone locks nobody out.
- Standard: S-14, S-15
- Suggested: the second step is a code from an app on the phone, with 10 one-time spare codes
- Screen: yes
- REQ-18.a: Given a person in charge, when they sign in with the right password only, then they are not let in until they enter the code.
- REQ-18.b: Given a staff member who is not in charge, when they switch the second step on, then the next sign-in asks for the code.
- REQ-18.c: Given a lost phone, when the person enters an unused spare code, then they are let in and that code stops working.

### REQ-19: Changes to sign-in details
Staff change their email address, which counts once it is confirmed, and are told when their password, email address or phone number was changed.
- Standard: S-16, S-17
- Screen: yes
- REQ-19.a: Given a changed password, email address or phone number, when it is saved, then a message says so, and for an email address it also goes to the old one.
- REQ-19.b: Given a new email address that is not yet confirmed, when the person signs in, then only the old address works.

### REQ-20: Close a staff account
A staff account can be closed, after the page says what goes, what stays and why.
- Standard: S-18
- Suggested: name, photo and contact details go; flats and history entries stay, shown as done by a former staff member
- Screen: yes
- REQ-20.a: Given a staff account, when it is closed after reading what goes and stays, then it can no longer sign in and its personal details are gone from the database.
- REQ-20.b: Given the closing page, when the person cancels, then nothing changes.

### REQ-21: A staff member's profile
Each staff member has a profile with photo, name, email address, phone number, password and signed-in devices.
- Source: 00-answers.md, "Our three people in the office"
- Suggested: the photo is optional, JPG or PNG up to 5 MB, with first letters in its place; only staff see photo and name, and both go when the account is closed
- Screen: yes
- REQ-21.a: Given a signed-in staff member, when they open "Profile" from the account menu and add a photo, then it shows at the top right.
- REQ-21.b: Given a file that is too large, harmful or not a picture, when it is uploaded, then it is refused with the files that work.

### REQ-22: Roles and permissions
What staff may do is set by roles, which are ticked together from a list of every permission.
- Standard: S-21, S-61, S-62, S-63, S-64
- Suggested: the website starts with one role, "Office", with every permission, and all three people have it
- Screen: yes
- REQ-22.a: Given the list of features, when it is compared with the website, then every action has a permission such as see, add, change or delete.
- REQ-22.b: Given a new role with "see flats" only, when it is given to a person, then they can see flats and can do nothing else.
- REQ-22.c: Given a person with one role directly and another through a group, when they use the website, then they can do what both roles allow.
- REQ-22.d: Given a person without any role or without the needed permission, when an action is called, then it is refused, and no permission can be given to a person alone.
- REQ-22.e: Given a signed-in person, when a permission is taken from their role or group, then their next click that needs it is refused.

### REQ-23: Somebody is always in charge
The last person in charge can't be removed and can't take away their own rights.
- Standard: S-22
- Screen: yes
- REQ-23.a: Given one person in charge, when somebody tries to close that account or take its role away, then it is refused with the reason.
- REQ-23.b: Given two people in charge, when one removes the other, then it works and one stays in charge.

### REQ-24: Change the website's settings and texts
Whoever is in charge changes people, texts, contact details and settings, the logo and the languages, and switches parts on and off, without a developer.
- Standard: S-25, S-73
- Suggested: the parts that can be switched off are visit requests and the page of answers; the only language at the start is English; settings are grouped by topic
- Screen: yes
- REQ-24.a: Given a new office phone number, office email address or text, when it is saved, then visitors see it without a new release.
- REQ-24.b: Given a new logo and a part switched off, when a visitor opens the website, then the logo shows and the part is gone.
- REQ-24.c: Given a language is added with its texts and switched on in the settings, when a visitor picks it, then those texts show without a new release.

### REQ-25: A history of who did what
Who did what and when is kept for everything that touches access or personal data, can be searched and can't be changed. History and monitoring are services of their own, fed through a queue.
- Standard: S-29, S-65
- Screen: yes
- REQ-25.a: Given a sign-in, a role change, an invitation or a change to a visit request, when the history is searched, then an entry shows who and when.
- REQ-25.b: Given any person, when they try to change or remove an entry, then there is no way to do it.
- REQ-25.c: Given the history service is stopped, when staff and visitors work, then everything goes on and each entry is there once it runs again.
- REQ-25.d: Given the monitoring service is stopped, when visitors send requests, then nothing waits for it and its entries arrive once it runs again.

### REQ-26: Failed messages
Staff see which emails failed or wait and why, and can try again.
- Standard: S-26
- Screen: yes
- REQ-26.a: Given the email service is down, when an email is due, then the page lists it with the reason and "Try again".
- REQ-26.b: Given a failed email and a working service, when a staff member chooses "Try again" twice, then it arrives once.

### REQ-27: The website's emails
One list names each email with its text, receiver, time and way. The sender is a name people know, answers reach the office, and what is not needed can be switched off.
- Standard: S-31, S-32, S-33
- Suggested: the sender is the agency's name; the office's new-request email can be switched off in the settings, while the visitor's "received" email and account emails stay on
- Screen: yes
- REQ-27.a: Given the list of emails, when each is caused in a test, then its text, receiver and time match the list.
- REQ-27.b: Given the office email is switched off, when a request is sent, then the office gets none, the request is in the list, and the visitor's email still goes.
- REQ-27.c: Given a visitor who answers the "received" email, when the answer is sent, then it arrives in the office's mailbox.

### REQ-28: The email service
The way of sending email is a connector that whoever is in charge sets up in the website, and one list names each outside service.
- Standard: S-66, S-53
- Screen: yes
- REQ-28.a: Given a second email provider set up with its keys and sender, when it is switched on, then a test email goes through it without a new release.
- REQ-28.b: Given wrong keys, when a test email is sent, then the page says why it failed and the old provider can be chosen again.
- REQ-28.c: Given the list of services, when it is compared with what the running website calls, then each is named with what for, what it gets to know, what it costs and who has the contract.

### REQ-29: Say that something is wrong
Every staff page has a way to say that something is wrong, with the page and the time.
- Standard: S-56
- Suggested: it goes by email to the person who looks after the website
- Screen: yes
- REQ-29.a: Given a staff member on a page, when they describe a problem and send it, then the email holds their words, the page and the time.
- REQ-29.b: Given an empty description or a lost connection, when it is sent, then the page says what to do and the words are not lost.

### REQ-30: A first result without help
A new visitor finds a flat and a new staff member adds one without help.
- Standard: S-55
- Screen: yes
- REQ-30.a: Given a person who never saw the website, when they look for a free flat and ask for a visit, then they finish without help.
- REQ-30.b: Given a new staff member and an empty list of flats, when they open it, then it says how to add the first flat, and they add one without help.

### REQ-31: Names, numbers and times of any country
Names, addresses and phone numbers of any country fit, and everybody sees times in their own time zone.
- Standard: S-60
- Screen: yes
- REQ-31.a: Given a name with accents and a phone number with another country code, when a visit is asked for, then both are saved as typed.
- REQ-31.b: Given a visitor in another time zone, when they give a time, then staff see it in their own time zone and the visitor's email shows it in the visitor's.

### REQ-32: Backups
After a failure the website runs again within 8 hours, with at most 24 hours of data lost.
- Source: 00-answers.md, "Running again within 8 hours, and at most 24 hours of data lost"
- Standard: S-48
- Screen: no
- REQ-32.a: Given yesterday's backup, when it is restored in a test, then the website runs within 8 hours with flats, photos and requests.
- REQ-32.b: Given a backup that failed, when 24 hours pass without a good one, then the person who looks after the website is told.

### REQ-33: Use on a phone
The website works well on a phone.
- Source: 00-answers.md, "It must work well on a phone, because most people look on their phone."
- Suggested: nothing scrolls sideways, buttons are at least 44 pixels high, tables become cards, and the main pages are at the bottom of the screen
- Screen: yes
- REQ-33.a: Given a phone 360 pixels wide, when a visitor searches, reads a flat and asks for a visit, then nothing scrolls sideways and every button can be tapped.
- REQ-33.b: Given the same phone, when a staff member adds a flat with photos and reads the requests, then everything can be done there too.

## Standard
| Point | Settled | From |
| --- | --- | --- |
| S-1 | Your own company: visitors have no account, three office people sign in, no money is taken | 00-answers.md, "Our three people in the office add and change the flats themselves, after signing in." |
| S-23 | Doesn't apply: no flat or request belongs to one person; all staff see and work on each of them | 00-answers.md, "Our three people in the office" |
| S-24 | Later | 00-answers.md, "A colleague stands in for someone who is away" |
| S-27 | Later | 00-answers.md, "A notice for all staff" |
| S-28 | Later | 00-answers.md, "A manager can see the site as a staff member sees it, only looking" |
| S-30 | Later | 00-answers.md, "A flat or request page shows what was changed, before and after" |
| S-34 | Doesn't apply: the website sends no advertising | 00-answers.md, "They get an email that says we received it" |
| S-35 | Email only | Assumed |
| S-36 | Later | 00-answers.md, "A day's news in one message, and none at night" |
| S-47 | 3 staff now, 10 in two years; other numbers as under Targets | Assumed |
| S-50 | Later | 00-answers.md, "Bring in your flats from an Excel file" |
| S-51 | Later | 00-answers.md, "Save lists, such as flats or requests, as a file" |
| S-52 | Later | 00-answers.md, "Bring back something deleted by mistake, for 30 days" |
| S-54 | Later | 00-answers.md, "Other programs can read and add things with a key" |
| S-57 | The person who looks after the website answers by email within 2 working days | 00-answers.md, "The person who looks after the website, by email, within 2 working days" |
| S-58 | Later | 00-answers.md, "Staff can read what is new and whether everything runs" |
| S-59 | English only | 00-answers.md, "English only." |
| S-69 | Later | 00-answers.md, "A short tour for a new staff member" |
| S-70 | Later | 00-answers.md, "Help pages with a search" |
| S-71 | No chat bot | 00-answers.md, "Should a chat bot answer questions about the website itself? It uses an AI service that costs money for each answer and reads what people ask. (suggested: No)" |
| S-74 | No other system | 00-answers.md, "No other system" |

## Out of scope
- Online applications for a flat, and any payment.
- Accounts for visitors, flat owners or tenants.
- Booking, confirming, moving or cancelling a visit on the website, and a calendar of free times.
- Emails to visitors other than "we received it".
- SMS and WhatsApp.
- Links to property portals, calendars or letting software.
- A map, and house numbers on the website.
- Languages other than English.
- A chat bot.

## Later
- A written description on each flat page.
- Energy rating, floor and lift, furnished, and pets on each flat page.
- A message field on the visit form.
- An email that tells waiting visitors that a flat was let.
- Deleting a flat.
- Bringing in the existing flats from a file.
- The other extras marked "Later" under Standard.
