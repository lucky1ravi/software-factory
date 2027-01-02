# Harbour Bikes

## Goal
People book a bicycle repair online, and the owner of the workshop sees what is to be done, who comes, and how the business is going.

## Users
- Visitor: sees what a repair costs.
- Customer: books repairs, mostly on a phone, and sees when a bike is ready.
- Workshop owner: runs the workshop from a laptop at the counter.

## Requirements

### REQ-1: Prices and booking
Anyone sees the prices. A customer books a repair with the bike, the work, a day and a time.
- Source: 00-request.md, "let people book a repair"
- Screen: yes

### REQ-2: Sign in
Customers and the workshop owner sign in, each on a page of their own. Customers can create an account and get a new password.
- Source: 00-request.md, "with an account"
- Screen: yes

### REQ-3: One repair
A customer sees what happens with a repair and what it costs, and can cancel it until the work begins.
- Source: 00-request.md, "see when it is ready"
- Screen: yes

### REQ-4: All repairs
The owner sees all repairs, finds one, and says when a bike is ready.
- Source: 00-request.md, "what is to be done today"
- Screen: yes

### REQ-5: Customers
The owner sees all customers, their contact details and their repairs, and can block one.
- Source: 00-request.md, "who my customers are"
- Screen: yes

### REQ-6: Message when ready
A customer gets an email when a bike is ready, and can switch it off.
- Source: 00-request.md, "an email when it is done"
- Screen: yes

### REQ-7: How the business is going
The owner sees the money taken and the number of repairs over time.
- Source: 00-request.md, "how we are doing"
- Screen: yes

### REQ-8: Change prices
The owner changes what can be booked and what it costs, and marks one offer as recommended.
- Source: 00-request.md, "I change the prices"
- Screen: yes

### REQ-9: Opening days
The owner sets the days of the week on which people can book.
- Source: 00-request.md, "closed on some days"
- Screen: yes

## Out of scope
- Closing a single date, such as a public holiday: the owner sets days of the week only.
- Moving repairs that are already booked when the owner closes their day: they stay as planned, and the owner calls the customer.
- Paying online: customers pay in the workshop when they pick the bike up.
- The price of a part: the workshop agrees it with the customer by phone. The product shows the price of the work only.
- Messages other than the email when a bike is ready, such as SMS.

## Later
- None
