# Reminders before a customer's turn

## Goal
Customers waiting in smart-queue are reminded before their turn comes. This gives them notice before they are called.

## What we know
- The request: "Please remind people before their turn comes." It calls itself a made-up trial of the lessons feature.
- smart-queue already notifies in the app and in the browser when the turn is near. The code map doesn't say when "near" is.
- It also notifies when the token is called, when the wait is 15 minutes longer than expected, and 30 minutes before an appointment.
- Email is possible but switched off by default. There is no SMS.
- Walk-in customers have no account and get no notifications.
- The code map shows no lessons feature.
- No date was given.

## Decisions
1. The reminder comes when 3 or fewer people are ahead in the customer's queue, or at once if that is so when they take the token. It replaces today's "near" message.
2. In the app only. We never pay for SMS.
3. Once for each token, and once more after a skip or a transfer to the end. None while held. The number 3 is fixed.
4. Every customer with an account and a waiting token gets it, including checked-in appointments, with no opt-in. Only that customer sees it. Walk-ins get none.
5. It stays in the app's notifications. It isn't sent again, staff aren't told, and the place in the queue doesn't change.
6. The other notifications stay as they are.
7. Words that only describe the request, such as that it is a trial, aren't asked about.
