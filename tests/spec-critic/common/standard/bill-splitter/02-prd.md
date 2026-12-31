# Restaurant bill splitter

## Goal
Anybody at a restaurant can type the bill, the tip and the number of people on their phone, and see what each one pays. This saves working it out by hand at the table.

## Users
- Visitor: anybody who has the link. Types a bill and reads the result, without signing in.

## Kind of product
| Word | Is it? | From |
| --- | --- | --- |
| accounts | No | 00-answers.md, "Nobody signs in" |
| company | No | 00-answers.md, "Anybody with the link can use it. Nobody signs in" |
| customers | No | 00-answers.md, "Anybody with the link can use it. Nobody signs in" |
| public | No | 00-answers.md, "Nobody signs in" |
| sells | No | 00-answers.md, "It takes no money" |
| messages | No | 00-answers.md, "sends no messages" |
| files | No | 00-answers.md, "takes no files" |
| services | No | 00-answers.md, "uses no services of others" |

## Targets
| Topic | Target | How it is measured | From |
| --- | --- | --- | --- |
| Users | About 200 people a day | Load test with 200 visits in one day | 00-answers.md, "About 200 people a day use it" |
| Busiest hour | At most 20 people at the same time, on Friday and Saturday evenings | Load test with 20 visitors at once | 00-answers.md, "at most 20 at the same time, on Friday and Saturday evenings" |
| Growth | 1,000 people a day next year | Load test with 1,000 visits in one day | 00-answers.md, "Next year it may be 1,000 people a day." |
| Speed | The page opens within 2 seconds, and the result shows within 1 second | Timed on a phone with a 4G connection | Assumed |
| Downtime | Unavailable for up to 1 day at a time; it hurts most on Friday and Saturday evenings | Look at how long an outage takes to notice and repair | Assumed |
| Personal data | Nothing is kept about anyone | Look at what the page saves and sends | 00-answers.md, "it keeps nothing about anyone" |
| Kept for | Doesn't apply: no bill is saved | Reload the page and see that the bill is gone | 00-answers.md, "no saved bills for now" |
| Laws | Used in any country; no special laws or trade rules | Look at what the page keeps about people, which is nothing | Assumed |
| Devices and browsers | Phones, with Chrome or Safari | Tried on a phone with Chrome and on a phone with Safari | 00-answers.md, "People open it on their phones, in Chrome or Safari." |

## Assumptions
- Speed: the page opens within 2 seconds and the result shows within 1 second. Your answer didn't give a time.
- Downtime: the page may be unavailable for up to one day at a time, and this hurts most on Friday and Saturday evenings. Your answer didn't say how long.
- Laws: people in any country may use it, and no special laws or trade rules apply. Your answer didn't name countries or laws.

## Requirements

### REQ-1: What each one pays
A visitor types the amount and the number of people, and with the tip the page shows what each one pays. Each share is rounded up to the next cent.
- Source: 00-request.md, "I type the amount, the tip in percent and the number of people, and it shows what each one pays."
- Source: 00-answers.md, "Each share is rounded up to the next cent."
- Suggested: money is shown with two decimals and no currency sign
- Suggested: the amount can be typed with a point or a comma before the cents, with at most two decimals and no separator for thousands
- Suggested: the result shows without pressing a button and follows each change; while a field is empty, there is no result and no message
- Screen: yes
- REQ-1.a: Given an amount of 100.00, a tip of 10 and 3 people, when the three fields are filled in, then each one pays 36.67.
- REQ-1.b: Given an amount of 90.00, a tip of 10 and 3 people, when the three fields are filled in, then each one pays exactly 33.00, with no extra cent.
- REQ-1.c: Given an amount typed as 12,50, a tip of 0 and 1 person, when the fields are filled in, then the person pays 12.50.
- REQ-1.d: Given a result on the page, when the visitor empties the amount field, then the result goes away and no message shows.

### REQ-2: Tip and total
The page shows the tip as money and the total of the bill with the tip.
- Source: 00-answers.md, "The page shows the tip and the total too."
- Suggested: the tip is worked out on the whole amount that is typed
- Suggested: the tip is rounded to the nearest cent, with half a cent going up, and the total and the shares are worked out from that rounded tip
- Screen: yes
- REQ-2.a: Given an amount of 40.00, a tip of 10 and 2 people, when the result shows, then the tip is 4.00, the total is 44.00 and each one pays 22.00.
- REQ-2.b: Given an amount of 0.05, a tip of 10 and 1 person, when the result shows, then the tip is 0.01 and the total is 0.06.

### REQ-3: The tip in percent
The tip is a whole number from 0 to 30 percent. The field starts at 10.
- Source: 00-answers.md, "The tip is a whole number from 0 to 30 percent, and starts at 10."
- Suggested: any other entry gets a message beside the field that says what to type, and no result
- Screen: yes
- REQ-3.a: Given a page that was just opened, when the visitor looks at the tip field, then it shows 10.
- REQ-3.b: Given an amount of 100.00 and 4 people, when the tip is set to 0 or to 30, then each one pays 25.00 or 32.50.
- REQ-3.c: Given an amount and a number of people, when the tip is typed as 31, -1 or 10.5, then a message shows beside the tip field and there is no result.

### REQ-4: The number of people
The bill is split among 1 to 20 people.
- Source: 00-answers.md, "The bill is split among 1 to 20 people."
- Suggested: any other entry, such as 0, 21 or 2.5, gets a message beside the field that says what to type, and no result
- Screen: yes
- REQ-4.a: Given an amount of 100.00 and a tip of 0, when the number of people is 1 or 20, then each one pays 100.00 or 5.00.
- REQ-4.b: Given an amount and a tip, when the number of people is typed as 0, 21 or 2.5, then a message shows beside that field and there is no result.

### REQ-5: A wrong amount
An amount of 0 or less, or one that isn't a number, gets a message beside the field, and no result.
- Source: 00-answers.md, "An amount of 0 or less, or one that isn't a number, gets a message beside the field, and no result."
- Screen: yes
- REQ-5.a: Given a tip and a number of people, when the amount is typed as 0 or -5, then a message beside the amount field says what to type, and there is no result.
- REQ-5.b: Given a result on the page, when the amount is changed to "abc", then a message shows beside the amount field and the result goes away.
- REQ-5.c: Given a message beside the amount field, when the visitor types 20.00, then the message goes away and the result shows.

### REQ-6: Open to anybody with the link
Anybody who has the link can use the page for free, without signing in.
- Source: 00-answers.md, "Anybody with the link can use it. Nobody signs in"
- Source: 00-answers.md, "It is free."
- Screen: yes
- REQ-6.a: Given somebody who has never seen the page, when they open the link, then the three fields are there, with no sign-in and no payment.
- REQ-6.b: Given 20 people with the link, when they use the page at the same time with different bills, then each one sees only the result of their own bill.

### REQ-7: Nothing is kept
The page keeps nothing about anyone and saves no bill.
- Source: 00-answers.md, "it keeps nothing about anyone"
- Source: 00-answers.md, "no saved bills for now"
- Screen: no
- REQ-7.a: Given a bill that was typed, when the page is reloaded, then the amount and the number of people are empty, the tip is 10 and there is no result.
- REQ-7.b: Given a visitor who types a bill, when what the page sends and saves is looked at, then nothing typed is sent anywhere or saved, and nothing records who visited.

### REQ-8: Calculating without a connection
Internet is needed to open the page. After that it calculates without it.
- Source: 00-answers.md, "Internet is needed to open the page; after that it calculates without it"
- Screen: yes
- REQ-8.a: Given an open page, when the phone loses its connection and the visitor types a bill, then the result shows as usual.
- REQ-8.b: Given a page opened earlier and still on the screen without a connection, when the visitor changes the number of people, then the result changes to match.

### REQ-9: A first result without help
Somebody who never saw the page gets their first result without help.
- Standard: S-55
- Screen: yes
- REQ-9.a: Given somebody who never saw the page, when they are asked to split a bill, then they get the result without anyone explaining the page.
- REQ-9.b: Given somebody who never saw the page and types a wrong entry, when they read the message beside the field, then they correct it and get the result without help.

### REQ-10: Use on a phone
The page works on phones, in Chrome and in Safari.
- Source: 00-answers.md, "People open it on their phones, in Chrome or Safari."
- Suggested: nothing needs scrolling sideways, and whatever can be tapped is at least 44 pixels high
- Screen: yes
- REQ-10.a: Given a phone with Chrome and a phone with Safari, when a bill is typed on each, then both show the same result.
- REQ-10.b: Given a phone screen 360 pixels wide, when the page shows a result or a message, then everything can be read and used without scrolling sideways.

## Standard
| Point | Settled | From |
| --- | --- | --- |
| S-1 | Anybody with the link uses it; it takes no money | 00-answers.md, "Anybody with the link can use it." |
| S-59 | English only; you check the words | 00-answers.md, "English only, and I check the words myself." |
| S-60 | Doesn't apply: the page takes no names, addresses or phone numbers and shows no times | 00-request.md, "I type the amount, the tip in percent and the number of people" |
| S-74 | No other system | 00-answers.md, "uses no services of others" |

## Out of scope
- Signing in and accounts.
- Taking money, sending messages such as each share by email or SMS, taking files such as a photo of the bill, and using services of others.
- A choice of currencies.
- Saved bills.
- Languages other than English.
- Counting visits.

## Later
- A largest amount that can be typed.
