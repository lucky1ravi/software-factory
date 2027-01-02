# Requirements

## Goal
The members of a sports club borrow the club's gear without phone calls, and the club knows where everything is.

## Users
- Members: about 400.
- Gear keepers: 5 volunteers.
- The secretary: one person.

## Requirements

### REQ-1: Sign in
A member signs in with the email address the club has and a password.

- REQ-1.a: Given a member with an account, when they sign in with the right password, then they see the list of gear.

### REQ-2: Way back for a forgotten password
A member who forgot the password gets a link by email and sets a new one.

- REQ-2.a: Given a member, when they ask for a new password, then an email with a link arrives, and the link works once for 30 minutes.

### REQ-3: Add a member
The club secretary adds a member with name and email address. Nobody signs up alone.

- REQ-3.a: Given the secretary, when they add a member, then that person gets an email to set a password.

### REQ-4: Three roles
A person is a member, a gear keeper or the secretary. The secretary sets the role.

- REQ-4.a: Given a member, when they open the page for adding gear, then it says that only a gear keeper can.

### REQ-5: Add a piece of gear
A gear keeper adds a piece of gear with a name, a kind, a number and a photo.

- REQ-5.a: Given a gear keeper, when they add "Tent 4", then it is in the list as free.

### REQ-6: List of gear
Everyone who is signed in sees all gear with its kind and whether it is free, out or in repair.

- REQ-6.a: Given 300 pieces of gear, when a member searches "tent", then only tents show, 25 to a page.

### REQ-7: Page of one piece of gear
It shows the photo, the state, and who has it until when.

- REQ-7.a: Given a tent that is out, when a member opens it, then they see who has it and the day it is due.

### REQ-8: Take gear out
A member takes a free piece of gear out for up to 14 days.

- REQ-8.a: Given a free tent, when a member takes it for 3 days, then it shows as out until that day.

### REQ-9: Not two at once
A piece of gear that is out can't be taken.

- REQ-9.a: Given two members who take the last free tent in the same second, when both confirm, then one gets it and the other is told it just went.

### REQ-10: Bring gear back
The member, or a gear keeper for them, marks the gear as back.

- REQ-10.a: Given a tent that is out, when it is marked as back, then it is free again and the history keeps who had it.

### REQ-11: My gear
A member sees what they have out and when each piece is due.

- REQ-11.a: Given a member with two pieces out, when they open "My gear", then both show, the one due first on top.

### REQ-12: Reserve gear for a day
A member reserves a piece of gear for days in the coming 60 days.

- REQ-12.a: Given a tent reserved for Saturday, when another member tries to take it until Sunday, then they are told it is reserved from Saturday.

### REQ-13: Cancel a reservation
A member cancels their own reservation, a gear keeper any.

- REQ-13.a: Given a reservation, when it is cancelled, then the days are free again.

### REQ-14: Calendar of one piece of gear
The page of a piece of gear shows the coming 60 days with what is reserved.

- REQ-14.a: Given a tent with two reservations, when a member opens its calendar, then both show with the member's name.

### REQ-15: Reminder before gear is due
The member gets an email the day before gear is due.

- REQ-15.a: Given gear due tomorrow, when it is 09:00, then the member gets one email that names the gear.

### REQ-16: Overdue gear
Gear that is not back on its day shows as overdue, and the member gets an email each morning.

- REQ-16.a: Given gear two days late, when a gear keeper opens the list, then it is marked overdue by 2 days.

### REQ-17: List of overdue gear
A gear keeper sees all overdue gear with the member and how late it is.

- REQ-17.a: Given no overdue gear, when the keeper opens the list, then it says that everything is back.

### REQ-18: Report damage
A member reports damage with a text and a photo when they bring gear back.

- REQ-18.a: Given a damage report, when it is sent, then the gear is in repair and can't be taken.

### REQ-19: Repair finished
A gear keeper writes what was repaired and sets the gear free again.

- REQ-19.a: Given gear in repair, when the keeper finishes the repair, then it is free and the page shows the repair.

### REQ-20: Take gear out of use
A gear keeper takes gear out of use for good. Its history stays.

- REQ-20.a: Given gear that is out, when the keeper tries to take it out of use, then they are told to get it back first.

### REQ-21: Deposit for costly gear
A gear keeper marks gear as costly. A member pays a deposit by card before taking it, and gets it back when the gear is back without damage.

- REQ-21.a: Given a costly tent, when a member takes it, then they pay the deposit first, and without payment it stays free.

### REQ-22: Keep a deposit
The secretary keeps a deposit, or a part of it, after a damage report, with a reason.

- REQ-22.a: Given a deposit and a damage report, when the secretary keeps half, then the member gets the other half and an email with the reason.

### REQ-23: Use of gear in a year
The secretary sees for each kind of gear how often it was out in a year, and saves the table as a file.

- REQ-23.a: Given a year with no use, when the secretary opens the table, then every kind shows 0.

### REQ-24: Remove a member
The secretary removes a member who has nothing out. Their name is taken out of the history after 30 days.

- REQ-24.a: Given a member with gear out, when the secretary tries to remove them, then they are told what has to come back first.

## Out of scope
- Selling gear.
- More than one club.
