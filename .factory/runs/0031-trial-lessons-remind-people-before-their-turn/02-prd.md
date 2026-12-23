# Reminders before a customer's turn

## Goal
Customers waiting in smart-queue are reminded before their turn comes, so that they have notice before they are called.

## Users
- Customer: has an account, takes a token or checks in for an appointment, and receives and reads the reminder.
- Staff: serves the queue as today, and is told nothing about reminders.
- Walk-in customer: gets no reminder.

## Requirements

### REQ-1: Remind when the turn is near
A customer with a waiting token is reminded when 3 or fewer people are ahead in their queue, or at once if that is so when they take the token. The number 3 is fixed.
- Source: 00-request.md, "Please remind people before their turn comes."
- Source: 00-answers.md, "remind the customer when 3 or fewer people are ahead in their queue, or at once if that is so when they take the token"
- Source: 00-answers.md, "The number is fixed."
- Suggested: "people ahead" means waiting tokens in the same department that will be called first; held, called and served ones don't count
- Suggested: the reminder shows the token number and how many people are ahead
- Screen: yes
- REQ-1.a: Given a customer with 4 people ahead, when 1 of them is called, then the customer gets one reminder that shows their token number and 3 people ahead.
- REQ-1.b: Given a queue with 2 people waiting, when a customer takes a token, then the customer gets the reminder at once, showing 2 people ahead.
- REQ-1.c: Given a customer with 5 people ahead, when 1 of them is called, then the customer gets no reminder.
- REQ-1.d: Given a customer with 5 people ahead, when 3 of them cancel, then the customer gets the reminder, showing 2 people ahead.

### REQ-2: Replace today's "near" message
The new reminder takes the place of the message that the app sends today when the turn is near.
- Source: 00-answers.md, "This replaces today's "near" message."
- Screen: yes
- REQ-2.a: Given a customer whose turn comes near, when 3 or fewer people are ahead, then the customer gets the new reminder and no other "near" message.
- REQ-2.b: Given a customer with more than 3 people ahead, when today's rule would have called the turn near, then the customer gets no "near" message.

### REQ-3: Remind in the app only
The reminder is given in the app only, not as a browser notification, email or SMS.
- Source: 00-answers.md, "in the app only, we never pay for SMS"
- Screen: yes
- REQ-3.a: Given a customer with the app open, when their reminder is due, then they see it in the app.
- REQ-3.b: Given a customer who has allowed browser notifications, when their reminder is due, then no browser notification appears for it.
- REQ-3.c: Given an installation with email switched on, when a reminder is due, then no email or SMS is sent for it.

### REQ-4: Remind only once for each token
A customer gets the reminder once for each token, except as in REQ-5.
- Source: 00-answers.md, "Once for each token."
- Screen: yes
- REQ-4.a: Given a customer who was reminded with 3 people ahead, when the number ahead drops to 2, then no second reminder is given.
- REQ-4.b: Given a reminded customer, when the number ahead rises to 4 and drops to 3 again without a skip or transfer of their token, then no second reminder is given.

### REQ-5: Remind again after a skip or transfer
A token that is skipped or transferred to the end of a queue gets the reminder once more when 3 or fewer people are ahead again.
- Source: 00-answers.md, "If it is skipped or transferred to the end, once more when 3 or fewer are ahead again."
- Suggested: this applies after every skip or transfer, and if 3 or fewer are already ahead at that moment, the reminder comes at once
- Screen: yes
- REQ-5.a: Given a reminded customer whose token is skipped to a place with 5 people ahead, when the number ahead drops to 3, then they get one more reminder.
- REQ-5.b: Given a reminded customer, when their token is transferred to a queue with 1 person waiting, then they get one more reminder at once, showing 1 person ahead.
- REQ-5.c: Given a token that was skipped and then reminded again, when the number ahead drops further, then no other reminder is given.

### REQ-6: No reminder while held
A customer gets no reminder while their token is held.
- Source: 00-answers.md, "No reminder while held."
- Suggested: when the hold ends, a token not yet reminded gets the reminder at once if 3 or fewer are ahead
- Screen: yes
- REQ-6.a: Given a held token that was not reminded, when 3 or fewer people are ahead of its place, then no reminder is given.
- REQ-6.b: Given that token, when the hold ends with 2 people ahead, then the customer gets one reminder.
- REQ-6.c: Given a token that was reminded before it was held, when the hold ends, then no second reminder is given.

### REQ-7: Remind every customer with an account
Every customer with an account who has a waiting token gets the reminder, including a checked-in appointment, without opting in.
- Source: 00-answers.md, "Every customer with an account who has a waiting token, including checked-in appointments, with no new opt-in."
- Source: 00-answers.md, "Walk-ins get none."
- Screen: yes
- REQ-7.a: Given a customer who has changed no settings, when their waiting token has 3 people ahead, then they get the reminder.
- REQ-7.b: Given a customer who checked in for an appointment, when their priority token has 3 or fewer people ahead, then they get the reminder.
- REQ-7.c: Given a walk-in customer, when their token has 3 or fewer people ahead, then no reminder is created.
- REQ-7.d: Given a token that is cancelled while more than 3 people are ahead, when the number ahead of its old place drops to 3, then no reminder is given.

### REQ-8: Show the reminder only to its customer
Only the customer who holds the token sees the reminder.
- Source: 00-answers.md, "Only that customer sees it."
- Screen: yes
- REQ-8.a: Given a reminder for one customer, when that customer opens their notifications, then the reminder is there.
- REQ-8.b: Given a reminder for one customer, when another customer, a staff member or an admin of any organization uses the app, then they can't see it.

### REQ-9: Keep the reminder for later
The reminder stays in the customer's in-app notifications to be read later. It isn't sent again.
- Source: 00-answers.md, "It stays in the app's notifications to be read later. It isn't sent again"
- Screen: yes
- REQ-9.a: Given a customer who lost the connection when the reminder was due, when they open the app again, then the reminder is in their notifications.
- REQ-9.b: Given a reminder that the customer has not read, when time passes and the number ahead drops, then no further reminder is given.

### REQ-10: No consequence for not reacting
If the customer doesn't see or react to the reminder, staff aren't told and the place in the queue doesn't change.
- Source: 00-answers.md, "staff aren't told, and the place in the queue doesn't change"
- Screen: no
- REQ-10.a: Given an unread reminder, when other customers are called, then the customer keeps their place in the queue.
- REQ-10.b: Given an unread reminder, when staff use their screen, then they get no message about it.

## Must stay the same
- The messages when a token is called, when the wait is 15 minutes longer than expected, and 30 minutes before an appointment stay as they are, including how they reach people.
- Who is next in a queue doesn't change.

## Out of scope
- SMS, email and browser notifications for this reminder.
- Reminders for walk-in customers.
- Changing the number 3.
- A setting to opt in to or out of the reminder.
- A "lessons" feature: the trial wording only describes the request.

## Later
- Show the reminder as a browser notification too, so that a customer can notice it without looking at the app.

## Changes
- REQ-2: the source now copies the words from 00-answers.md exactly, without the backslashes that had been added before the quotation marks.
