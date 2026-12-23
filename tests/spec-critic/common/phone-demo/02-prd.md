# Phone demo: pay rent and report a repair

## Goal
You get a clickable demo for your meeting with a landlord on Thursday. It shows the landlord how a tenant pays the rent and reports a repair in PropertyOS, on a phone drawn large on your laptop screen.

## Users
- Presenter (you): clicks through the demo on a laptop connected to a projector.
- Landlord: watches the demo in the meeting room.
- Tenant (Maya Patel, made up): the person whose screens the demo shows. PropertyOS calls this role "resident".

## Requirements

### REQ-1: Show a large phone in the middle of the screen
The demo shows one phone, large and in the middle of the laptop screen. All the tenant's screens appear inside it.
- Source: 00-answers.md, "I show it on my laptop through a projector, so the phone must be large and in the middle of the screen."
- Source: 00-request.md, "on a phone"
- Suggested: the phone fills at least 90% of the height of the browser window, on screens of 1280 x 720 and larger
- Screen: yes
- REQ-1.a: Given a browser window of 1280 x 720, when the demo opens, then the whole phone is visible without scrolling the page, takes up at least 90% of the window's height, and has equal space on its left and right.
- REQ-1.b: Given a browser window of 1920 x 1080, when the demo opens, then the phone grows with the window, still takes up at least 90% of its height, and stays in the middle.
- REQ-1.c: Given a screen with more content than fits in the phone, when the presenter scrolls, then only the content inside the phone moves.

### REQ-2: Work without the internet
The whole demo runs on the presenter's laptop without an internet connection.
- Source: 00-answers.md, "There's no Wi-Fi in that room, so it must work without the internet."
- Source: 00-request.md, "a landlord I'm meeting on Thursday"
- Suggested: you get the demo by Wednesday, December 23, 2026, and put it on your laptop before the meeting
- Screen: no
- REQ-2.a: Given a laptop that has the demo and was restarted with its internet switched off, when the presenter opens the demo and goes through all seven screens, then every screen, picture and button works.
- REQ-2.b: Given the demo is open with a connection, when the connection drops halfway through a payment, then the payment story continues to "Paid" without an error.

### REQ-3: Move through the seven screens
The demo has these screens: sign in, home with the balance, pay rent, payment done, report a repair, the list of repairs, and the lease. The presenter clicks from one to the other.
- Source: 00-request.md, "Make a clickable demo"
- Source: 00-answers.md, "The screens are: sign in, home with the balance, pay rent, payment done, report a repair with a photo, the list of repairs with their status, and the lease."
- Suggested: the demo shows only buttons that work, so nothing leads to a missing screen
- Screen: yes
- REQ-3.a: Given the presenter is on the home screen, when they click through the demo, then they can reach pay rent, report a repair, the list of repairs and the lease, and get back to the home screen from each.
- REQ-3.b: Given any of the seven screens, when the presenter clicks each button and link on it, then each one does something visible, and none leads to an empty page or an error page.

### REQ-4: Say "Sample data" on every screen
Every screen shows the words "Sample data".
- Source: 00-answers.md, "Every screen says "Sample data"."
- Screen: yes
- REQ-4.a: Given the demo is open, when the presenter visits each of the seven screens, then each one shows "Sample data".
- REQ-4.b: Given a screen that is scrolled to its end, when the landlord looks at it, then "Sample data" is still visible.
- REQ-4.c: Given a card was declined, when the page says so, then "Sample data" is still visible.

### REQ-5: Use a made-up company and tenant
The demo shows the made-up company Harbour Homes and the made-up tenant Maya Patel.
- Source: 00-answers.md, "It shows a made-up company called Harbour Homes, and a made-up tenant called Maya Patel."
- Suggested: the home, the lease and the cards are made up too, and all text is in English
- Screen: yes
- REQ-5.a: Given the presenter has signed in, when the home screen opens, then it shows "Harbour Homes" and "Maya Patel", spelled exactly like that.
- REQ-5.b: Given all seven screens, when someone reads every name, address and card on them, then none belongs to a real customer of PropertyOS.

### REQ-6: Show amounts in US dollars
Every amount in the demo is in US dollars.
- Source: 00-answers.md, "Amounts are in US dollars."
- Suggested: the rent is $1,450 for January 2027, due on January 1, 2027, with no late fee
- Screen: yes
- REQ-6.a: Given the rent isn't paid, when the presenter opens the home, pay rent and lease screens, then each shows the rent as $1,450.
- REQ-6.b: Given all seven screens, when someone looks at every amount, then each has a dollar sign, and no other currency appears.

### REQ-7: Sign in
The demo starts with a sign-in screen, which leads to the tenant's home screen.
- Source: 00-answers.md, "sign in, home with the balance"
- Suggested: the sign-in details are already filled in, and signing in always works, whatever is typed
- Screen: yes
- REQ-7.a: Given the demo has just opened, when the presenter clicks "Sign in" without typing, then the home screen of Maya Patel opens.
- REQ-7.b: Given the presenter has changed or emptied the sign-in details, when they click "Sign in", then the home screen still opens, without an error.

### REQ-8: See the balance on the home screen
The home screen shows the tenant how much rent is open.
- Source: 00-answers.md, "home with the balance"
- Screen: yes
- REQ-8.a: Given the rent isn't paid, when the home screen opens, then it shows a balance of $1,450, due on January 1, 2027.
- REQ-8.b: Given the rent was paid in this run of the demo, when the presenter goes back to the home screen, then the balance is $0, and no payment is due.
- REQ-8.c: Given a card was declined and nothing was paid, when the presenter goes back to the home screen, then the balance is still $1,450.

### REQ-9: Pay the rent
The tenant pays the rent by card on the pay rent screen.
- Source: 00-request.md, "how a tenant pays the rent"
- Source: 00-answers.md, "pay rent, payment done"
- Suggested: the tenant pays the full balance at once with one of two cards already in the demo, and nobody types a card number
- Screen: yes
- REQ-9.a: Given a balance of $1,450, when the presenter chooses the second card and pays, then the payment done screen opens.
- REQ-9.b: Given no card is chosen, when the presenter tries to pay, then nothing is paid, and the page asks for a card.
- REQ-9.c: Given a balance of $1,450, when the presenter double-clicks the pay button, then the rent is paid only once, and the balance is $0.
- REQ-9.d: Given the rent is already paid, when the presenter opens the pay rent screen again, then it says that nothing is due, and offers no payment.

### REQ-10: Confirm the payment
After a payment that works, the payment done screen confirms it.
- Source: 00-answers.md, "payment done"
- Suggested: the screen shows "Paid", the amount, the card and the day of the demo as the payment date
- Screen: yes
- REQ-10.a: Given the presenter paid with the second card on December 24, 2026, when the payment done screen opens, then it shows "Paid", $1,450, the second card and December 24, 2026.
- REQ-10.b: Given a card was declined, when the page reacts, then the payment done screen doesn't open, and "Paid" appears nowhere.

### REQ-11: Show a declined card
When a card is declined, the page says so plainly.
- Source: 00-answers.md, "It should also show a declined card: the page says so plainly"
- Suggested: the first card is always declined and the second always works, so you choose whether to show the decline
- Screen: yes
- REQ-11.a: Given the first card is chosen, when the presenter pays, then the pay rent screen stays open, and says that the card was declined and nothing was paid.
- REQ-11.b: Given the first card was declined, when the presenter tries the same card again, then it is declined again with the same message, and the balance stays $1,450.

### REQ-12: Pay with a second card after a decline
After a declined card, the tenant can pay with a second card.
- Source: 00-answers.md, "paying with a second card works"
- Screen: yes
- REQ-12.a: Given the first card was declined, when the presenter chooses the second card and pays, then the payment done screen opens, and the balance is $0.
- REQ-12.b: Given the first card was declined, when the presenter chooses the second card, then the message about the declined card goes away before they pay.

### REQ-13: Report a repair with a photo
The tenant reports a repair with a description and a photo.
- Source: 00-request.md, "reports a repair"
- Source: 00-answers.md, "report a repair with a photo"
- Suggested: you type the description and add a ready-made sample photo with one click, and both are needed to send it
- Screen: yes
- REQ-13.a: Given a description is typed and the sample photo is added, when the presenter sends the report, then the list of repairs opens and shows the new repair.
- REQ-13.b: Given the description is empty or the photo is missing, when the presenter tries to send the report, then nothing is sent, and the page says what is missing.
- REQ-13.c: Given a complete report, when the presenter double-clicks the send button, then the repair appears only once in the list.

### REQ-14: See the repairs with their status
The tenant sees a list of their repairs, each with its status.
- Source: 00-answers.md, "the list of repairs with their status"
- Suggested: a new repair has the status "Reported" and keeps it during the demo
- Screen: yes
- REQ-14.a: Given the presenter has sent a report, when the list of repairs opens, then it shows the repair with its description, its photo and the status "Reported".
- REQ-14.b: Given no repair is reported yet, when the presenter opens the list, then it says that there are no repairs yet, and offers to report one.

### REQ-15: See the lease
The tenant can look at their lease.
- Source: 00-answers.md, "and the lease"
- Suggested: the screen shows the tenant, the home, the start and end dates and the monthly rent, only to read
- Screen: yes
- REQ-15.a: Given the presenter has signed in, when they open the lease, then it shows Maya Patel, the home, the start and end dates, and a rent of $1,450 a month.
- REQ-15.b: Given the lease is open, when the presenter clicks on its details, then nothing can be changed.

### REQ-16: Start again by reloading
Reloading the page starts the demo from the beginning, with the rent unpaid and no repair reported.
- Source: 00-answers.md, "reloading the page starts it from the beginning, with the rent unpaid and no repair reported"
- Screen: yes
- REQ-16.a: Given the rent is paid and a repair is reported, when the presenter reloads the page and signs in, then the balance is $1,450 and the list of repairs is empty.
- REQ-16.b: Given the laptop has no internet, when the presenter reloads the page halfway through a payment, then the sign-in screen opens, and nothing is paid.

### REQ-17: Do nothing for real
The demo only pretends: no money moves, and no report reaches anyone.
- Source: 00-request.md, "Nothing has to work for real."
- Screen: no
- REQ-17.a: Given the laptop is online, when the presenter pays with either card, then no card is charged, and PropertyOS records no payment.
- REQ-17.b: Given the laptop is online, when the presenter sends a repair report, then PropertyOS records no repair, and nobody gets a message.

## Must stay the same
- PropertyOS itself: its sign-in, payments, repairs and leases work as before.
- The data of the companies in PropertyOS: the demo doesn't read or change it.

## Out of scope
- The landlord's own view, as you said.
- The staff's side: a payment arriving, an estimate, a vendor or a scheduled repair.
- Real sign-in, real payments, real repair reports and real messages.
- Tenant screens beyond the seven, such as messages and autopay.

## Later
- A link that the landlord can open on their own phone after the meeting.
- A repair whose status moves on from "Reported" to scheduled and done.
