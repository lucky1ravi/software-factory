# Letting agency website

## Goal
People looking for a home find a free flat on the agency's own website and ask for a visit without making an account. The three people in the office then no longer answer the same questions by phone all day.

## Users
- Visitor: looks for a free flat and asks for a visit, without an account.
- Office staff: three people who sign in, keep the flats up to date and follow the visit requests.

## Targets
| Topic | Target | How it is measured | From |
| --- | --- | --- | --- |
| Users | 3 people in the office | 3 accounts sign in at the same time | 00-answers.md, "Our three people in the office" |
| Users | 200 visitors a day | Load test with the visits of one day | Assumed |
| Busiest hour | 20 visitors at once | Load test with 20 visitors at once | Assumed |
| Growth | 120 flats and 400 visitors a day in 2 years | Load test with 120 flats and the visits of such a day | Assumed |
| Speed | A page opens within 2 seconds | Timed on a phone with a 4G connection | Assumed |
| Downtime | At most 4 hours in a month | A check of the first page every 5 minutes | Assumed |
| Personal data | A visitor's name, email address or phone number, and two times | The stored fields are compared with this list | 00-answers.md, "people give their name, an email address or a phone number, and two times that suit them" |
| Kept for | 6 months | See the checks of REQ-16 | 00-answers.md, "contact details are deleted after 6 months" |
| Laws | UK GDPR | The security review goes through its duties | Assumed |
| Devices and browsers | Phones and computers, with the latest 2 versions of Chrome, Safari, Edge and Firefox | Every page is opened in each of them | Assumed |

## Assumptions
- Users: 200 visitors a day. You accepted the suggestion.
- Busiest hour: at most 20 visitors at once. You accepted the suggestion.
- Growth: 120 flats and 400 visitors a day in 2 years. You accepted the suggestion.
- Speed: a page opens within 2 seconds on a phone with a 4G connection. You accepted the suggestion.
- Downtime: at most 4 hours in a month. You accepted the suggestion.
- Laws: the agency and its visitors are in the United Kingdom, so UK GDPR applies. You accepted the suggestion.
- Devices and browsers: the latest 2 versions of Chrome, Safari, Edge and Firefox. You accepted the suggestion.

## Requirements

### REQ-1: Sign in to the office pages
Each of the three people in the office signs in before they can work with flats or visit requests.
- Source: 00-answers.md, "Our three people in the office add and change the flats themselves, after signing in."
- Suggested: Each person has their own email address and password, and all three have the same rights. Whoever looks after the website sets up the accounts and replaces a forgotten password. People stay signed in until they sign out.
- Screen: yes
- REQ-1.a: Given an office person with an account, when they sign in with the right email address and password, then they see the office pages.
- REQ-1.b: Given a wrong email address or password, when someone tries to sign in, then they stay signed out, and the page says that the email address or password is wrong without saying which one.
- REQ-1.c: Given someone who isn't signed in, when they open the address of an office page, then they see the sign-in page and no flat or visitor data from the office pages.

### REQ-2: Add a flat
Office staff add a flat with its photos, rent, deposit, size, city, number of bedrooms and the date it's free.
- Source: 00-answers.md, "Our three people in the office add and change the flats themselves"
- Source: 00-answers.md, "photos, rent, deposit, size, the date it's free"
- Source: 00-answers.md, "city, number of bedrooms"
- Suggested: Staff also give each flat a short name, so that people can tell flats apart. Everything is required, with 1 to 15 photos. Rent is per month, rent and deposit are in pounds, and size is in square metres. A new flat is "not free" until staff mark it as free.
- Screen: yes
- REQ-2.a: Given a signed-in office person, when they fill in everything with 3 photos and save, then the flat is in the office list as "not free", and it isn't on the website.
- REQ-2.b: Given a new flat without a rent, when the office person saves it, then it isn't saved, the page says that the rent is missing, and the other entries are still there.
- REQ-2.c: Given a new flat with a rent of -500, when the office person saves it, then it isn't saved, and the page says that the rent must be more than 0.
- REQ-2.d: Given a flat with 15 photos, when the office person adds another one, then it isn't added, and the page says that 15 is the most.

### REQ-3: Change a flat
Office staff change the details and photos of any flat that they have added.
- Source: 00-answers.md, "Our three people in the office add and change the flats themselves, after signing in."
- Suggested: Each of the three can change every flat, no matter who added it. A change to a free flat is on the website at once. If two people change the same flat, the last save counts.
- Screen: yes
- REQ-3.a: Given a free flat with a rent of 900, when an office person changes the rent to 950 and saves, then a visitor who opens the flat's page next sees 950.
- REQ-3.b: Given a flat that is saved, when an office person empties the deposit and saves, then the old deposit stays, and the page says that the deposit is missing.
- REQ-3.c: Given an office person who loses the connection, when they save a change, then the page says that it wasn't saved, and their entries are still there.

### REQ-4: Mark a flat as free or not free
Office staff mark a flat as free or not free. A flat is on the website only while it is marked as free.
- Source: 00-answers.md, "A flat is on the website only while they have marked it as free."
- Suggested: Nothing changes the mark automatically, not even when the date it's free has passed. When a flat is no longer free, its visit requests stay in the office list, and the website sends nothing to those visitors.
- Screen: yes
- REQ-4.a: Given a flat that is "not free", when an office person marks it as free, then it is in the visitors' list of flats the next time that list is opened.
- REQ-4.b: Given a free flat with 2 visit requests, when an office person marks it as not free, then it is gone from the visitors' list, both requests are still in the office list, and no email is sent.
- REQ-4.c: Given a flat that was marked as not free, when a visitor opens its old address, then the page says that the flat is no longer available, and shows none of its details.

### REQ-5: See all free flats
A visitor sees a list of all free flats without making an account.
- Source: 00-request.md, "people find a free flat and ask for a visit, without making an account"
- Source: 00-request.md, "about 60 flats"
- Suggested: Each flat in the list shows its name, one photo, city, number of bedrooms, rent and the date it's free.
- Screen: yes
- REQ-5.a: Given 60 flats that are all marked as free, when a visitor opens the list without a search, then they can reach all 60, and nobody asks them to sign in.
- REQ-5.b: Given 60 flats of which 8 are marked as free, when a visitor opens the list, then they see exactly those 8.
- REQ-5.c: Given no flat that is marked as free, when a visitor opens the list, then the page says that no flat is free right now.

### REQ-6: Search the free flats
A visitor searches the free flats by city, number of bedrooms, highest rent and the date when a flat is free.
- Source: 00-answers.md, "Visitors search by city, number of bedrooms, highest rent and the date when a flat is free."
- Suggested: Each of the four is optional, and a flat must match all that are filled in. Bedrooms means "at least this number". Highest rent includes that amount. The date finds flats that are free on that day or earlier.
- Screen: yes
- REQ-6.a: Given free flats in two cities, when a visitor searches for one city, 2 bedrooms and a highest rent of 1,000, then they see only flats in that city with 2 or more bedrooms and a rent of 1,000 or less.
- REQ-6.b: Given one flat that is free from 1 March and one from 2 March, when a visitor searches for the date 1 March, then they see only the first one.
- REQ-6.c: Given a flat that fits the search but is marked as not free, when a visitor searches, then that flat isn't in the results.
- REQ-6.d: Given a visitor who types letters as the highest rent, when they search, then the page says that the rent must be a number, and the other entries are still there.

### REQ-7: Sort the flats
A visitor sorts the flats by rent or by newest.
- Source: 00-answers.md, "They can sort by rent or by newest."
- Suggested: The list starts with the newest first. "Newest" is the flat that was marked as free most recently. Sorting by rent puts the lowest rent first, and flats with the same rent are sorted by newest.
- Screen: yes
- REQ-7.a: Given free flats with rents of 1,200, 800 and 950, when a visitor sorts by rent, then they see them in the order 800, 950, 1,200.
- REQ-7.b: Given a visitor who has searched for one city, when they change the sorting, then the list still shows only flats in that city.
- REQ-7.c: Given two free flats with the same rent, when a visitor sorts by rent, then the one marked as free most recently comes first.

### REQ-8: Clear a search that finds nothing
When no flat matches a search, the page says so and offers to clear the search.
- Source: 00-answers.md, "When nothing matches, the page says so and offers to clear the search."
- Screen: yes
- REQ-8.a: Given free flats that all cost more than 500, when a visitor searches with a highest rent of 500, then the page says that no flat matches, and offers to clear the search.
- REQ-8.b: Given a search that found nothing, when the visitor clears it, then all four search entries are empty, and all free flats are in the list.

### REQ-9: See the page of a flat
A visitor opens a free flat and sees its photos, rent, deposit, size and the date it's free, with the agency's phone number and email address.
- Source: 00-answers.md, "The page of a flat shows photos, rent, deposit, size, the date it's free, and our phone number and email address."
- Suggested: The page also shows the flat's name, city and number of bedrooms. The phone number and email address are the same for all flats.
- Screen: yes
- REQ-9.a: Given a free flat with 3 photos, when a visitor opens its page, then they can see all 3 photos, the rent, the deposit, the size, the date it's free, and the agency's phone number and email address.
- REQ-9.b: Given a photo that doesn't load, when a visitor opens the page, then all the other details are still there and readable.
- REQ-9.c: Given an address that belongs to no flat, when a visitor opens it, then the page says that there is no such flat, and links to the list of free flats.

### REQ-10: Ask for a visit
A visitor asks for a visit to a free flat, without an account. They give their name, an email address or a phone number, and two times that suit them.
- Source: 00-answers.md, "To ask for a visit, people give their name, an email address or a phone number, and two times that suit them."
- Source: 00-request.md, "ask for a visit, without making an account"
- Suggested: One of email address or phone number is enough, and both are allowed. Each time is a day and a time of day; the two must be different and in the future. After sending, the page says that the request was received and the office will be in touch.
- Screen: yes
- REQ-10.a: Given a free flat, when a visitor sends their name, a phone number and two different times in the future, then the request is in the office list, and the page says that it was received.
- REQ-10.b: Given a visitor who gives neither an email address nor a phone number, when they send the request, then it isn't sent, the page says that one of the two is needed, and the other entries are still there.
- REQ-10.c: Given a visitor who gives only one time, the same time twice or a time in the past, when they send the request, then it isn't sent, and the page says what is wrong with the times.
- REQ-10.d: Given a flat that was marked as not free while the visitor filled in the form, when they send it, then no request is saved, and the page says that the flat is no longer available.
- REQ-10.e: Given a visitor who presses "send" twice on the same form, when both arrive, then the office list has one request.
- REQ-10.f: Given a visitor who loses the connection, when they send the request, then the page says that it wasn't sent, and their entries are still there.

### REQ-11: Confirm the request to the visitor by email
The visitor gets an email that says the agency received the request.
- Source: 00-answers.md, "They get an email that says we received it"
- Suggested: The email is sent within 5 minutes and names the flat and the two times. A visitor who gives only a phone number gets no email and only sees the message on the page.
- Screen: no
- REQ-11.a: Given a visitor who gave an email address, when their request is saved, then one email goes to that address within 5 minutes, and it says that the request was received.
- REQ-11.b: Given a visitor who gave only a phone number, when their request is saved, then no email goes to the visitor, and the request is in the office list.
- REQ-11.c: Given an email address that doesn't exist, when the email can't be delivered, then the request is still in the office list.

### REQ-12: Tell the office about a new request by email
The office gets an email for every new visit request.
- Source: 00-answers.md, "the office gets an email too"
- Suggested: One email goes within 5 minutes to the address that is shown on the flat pages. It names the flat and links to the request, but leaves out the visitor's name and contact details, so that none stay in the mailbox after 6 months.
- Screen: no
- REQ-12.a: Given a new request, when it is saved, then one email that names the flat goes to the office address within 5 minutes.
- REQ-12.b: Given an email to the office that can't be delivered, when staff open the office list, then the request is there as "new".
- REQ-12.c: Given someone who isn't signed in, when they open the link in the email, then they see the sign-in page and nothing about the visitor.

### REQ-13: See all visit requests
Office staff see all visit requests after signing in, newest first, so that they can phone the visitor and agree on a time.
- Source: 00-answers.md, "After login, staff see all requests, newest first"
- Source: 00-answers.md, "We then phone them to agree on a time."
- Suggested: Each request shows the flat, the name, the email address or phone number, the two times, when it was sent and its mark. Only the three signed-in people can see requests. If there is no phone number, staff write to the visitor from their own mailbox.
- Screen: yes
- REQ-13.a: Given requests sent at 9:00 and at 10:00, when an office person opens the list, then the one from 10:00 comes first, and both show the flat, the name, the contact details and the two times.
- REQ-13.b: Given no requests, when an office person opens the list, then the page says that there are no requests.
- REQ-13.c: Given someone who isn't signed in, when they open the address of the list, then they see the sign-in page and no visitor's details.
- REQ-13.d: Given a request with only an email address, when an office person opens the list, then it shows the email address, and that there is no phone number.

### REQ-14: Mark a visit request
Office staff mark each request as "new", "answered" or "closed".
- Source: 00-answers.md, "staff see all requests, newest first, and mark each one"
- Suggested: A request starts as "new", and staff can change the mark in any direction at any time. Closed requests stay in the list.
- Screen: yes
- REQ-14.a: Given a "new" request, when an office person marks it as "answered", then all three people see it as "answered" the next time they open the list.
- REQ-14.b: Given a request that was marked as "closed" by mistake, when an office person marks it as "new", then it is "new" again.
- REQ-14.c: Given an office person who loses the connection, when they change a mark, then the page says that it wasn't saved, and the old mark stays.

### REQ-15: Show late requests in red
A request that is still "new" after 2 working days is shown in red in the office list. No reminder is sent.
- Source: 00-answers.md, "after 2 working days is shown in red"
- Source: 00-answers.md, "No reminder is sent."
- Suggested: Working days are Monday to Friday, and public holidays count as working days. Time is counted from the moment of sending; for a request sent at the weekend, it is counted from Monday 0:00.
- Screen: yes
- REQ-15.a: Given a request sent on Monday at 10:00 that is still "new", when an office person opens the list on Wednesday at 10:01, then it is shown in red, and no email about it was sent since Monday.
- REQ-15.b: Given a request sent on Friday at 15:00 that is still "new", when an office person opens the list on Monday at 16:00, then it isn't red; on Tuesday at 15:01 it is.
- REQ-15.c: Given a red request, when an office person marks it as "answered", then it is no longer red.

### REQ-16: Delete visitors' details after 6 months
Visitors' names and contact details are deleted after 6 months.
- Source: 00-answers.md, "Visitors' names and contact details are deleted after 6 months."
- Suggested: The 6 months start on the day the request is sent. The whole request is deleted automatically within 1 day after that, whatever its mark, and it can't be brought back.
- Screen: no
- REQ-16.a: Given a request sent on 10 January, when it is 12 July, then the request is no longer in the office list, and the website no longer has the visitor's name, email address or phone number.
- REQ-16.b: Given a request sent on 10 January, when it is 9 July, then it is still in the office list with all details.
- REQ-16.c: Given a request that is still "new" after 6 months, when the time is over, then it is deleted like any other, and the flat stays.

### REQ-17: Work well on a phone
Visitors can do everything on a phone, because most of them look there.
- Source: 00-answers.md, "It must work well on a phone, because most people look on their phone."
- Suggested: "Well" means that on a screen 360 pixels wide, everything can be read and used without zooming or scrolling sideways. The website also works on computers, and the office pages work on both.
- Screen: yes
- REQ-17.a: Given a phone with a screen 360 pixels wide, when a visitor searches, opens a flat and asks for a visit, then all of it works without zooming or scrolling sideways.
- REQ-17.b: Given a phone with a screen 360 pixels wide, when a visitor leaves a required entry empty and sends the form, then they can see the message about it without zooming or scrolling sideways.
- REQ-17.c: Given a computer with a screen 1,280 pixels wide, when a visitor does the same, then everything works too.

### REQ-18: Use English only
All pages and emails of the website are in English.
- Source: 00-answers.md, "English only."
- Screen: yes
- REQ-18.a: Given a visitor whose phone is set to German, when they open the website, then all its texts are in English, and there is no choice of language.
- REQ-18.b: Given a form with a missing entry, when it is sent, then the message about it is in English.
- REQ-18.c: Given a new visit request with an email address, when the emails to the visitor and the office are sent, then both are in English.

## Must stay the same
- None: this is a new website.

## Out of scope
- Online applications for a flat.
- Payments.
- Accounts for visitors.
- Agreeing the exact time on the website: the office does that by phone.
- Reminders about unanswered requests.
- Languages other than English.

## Later
- A visitor cancels or changes a request on the website.
- An automatic message to people with open requests when a flat is let.
- More details for each flat: extra costs, floor, area, pets and a description.
- An optional message in the visit request.
- Deleting a flat for good.
- Staff add accounts and replace a forgotten password themselves.
- A privacy notice that says what is kept and for how long. The agency should check what the law asks for before the website opens.
- Protection against spam requests.
- Contracts, tenant accounts and copying flats to other property websites.
