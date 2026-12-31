# Club things: know who has what

## The problem
The club's list is on paper. Nobody sees which things are out, and which are late.

## Users
- **Keeper:** the one person who looks after the club's things. No sign-in: it is one computer in the club room.

## Requirements

### REQ-1: Add and change a thing
- Screen: yes
- REQ-1.a: A thing has a name, a place where it's kept, and a note that may stay empty. After adding it, it's in the list.
- REQ-1.b: Name, place and note can be changed later.

### REQ-2: See all things
- Screen: yes
- REQ-2.a: The list shows the name, the place, and whether it's in the club room, lent or late. Lent and late ones show who has it and until when.
- REQ-2.b: The keeper can search by name, place and borrower, and show only what is in, lent or late.
- REQ-2.c: A thing is late from the day after the day it should be back.

### REQ-3: Lend a thing
- Screen: yes
- REQ-3.a: The keeper enters who borrows it, and the day it should be back. The day is today or later.
- REQ-3.b: A thing is with one person at a time.

### REQ-4: Take a thing back
- Screen: yes
- REQ-4.a: One click takes it back. The loan keeps the day on which it came back.

### REQ-5: Delete a thing
- Screen: yes
- REQ-5.a: A thing can be deleted, with all its earlier loans.

### REQ-6: See all loans
- Screen: yes
- REQ-6.a: A page shows all loans of all things, the newest first: thing, borrower, from, until, and when it came back.

## How big it gets
The club has about 500 things and lends 1,000 times a year.

## Not included
Several users, reminders to borrowers, and any server.
