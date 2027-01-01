# Simple to-do list

## Goal
The 12 people of your team each get a to-do list of their own. They add tasks, tick them off when done, and delete them, and nobody sees the list of someone else.

## Users
- Member: one of the people of your team. Uses their own list and their own account.
- Admin: you. Uses your own list too, and also invites and removes people and manages roles and settings. Sees nobody else's tasks.

## Kind of product
| Word | Is it? | From |
| --- | --- | --- |
| accounts | Yes | 00-answers.md, "Each of them has their own list, and nobody sees the list of someone else." |
| company | Yes | 00-answers.md, "Only the 12 people of my own team use it." |
| customers | No | 00-answers.md, "Only the 12 people of my own team use it." |
| public | No | 00-answers.md, "Only the 12 people of my own team use it." |
| sells | No | Assumed |
| messages | Yes | 00-answers.md, "Yes, only these, by email" |
| files | Yes | 00-answers.md, "Yes, a picture that I upload" |
| services | Yes | 00-answers.md, "The one your company already has, under its contract" |

## Targets
| Topic | Target | How it is measured | From |
| --- | --- | --- | --- |
| Users | 12 people | Test with 12 accounts | 00-answers.md, "Only the 12 people of my own team use it." |
| Busiest hour | 12 people at the same moment, between 8 and 9 in the morning | Load test with 12 accounts at once | 00-answers.md, "between 8 and 9 in the morning, all 12 at the same time" |
| Growth | 30 people next year | Load test with 30 accounts at once | 00-answers.md, "Next year we may be 30 people." |
| Growth | Up to 1,000 tasks for each person after 2 years, done ones included | Load test with 30 accounts of 1,000 tasks each | Assumed |
| Speed | The list opens within 2 seconds, and an action finishes within 1 second | Timed on a laptop and on an iPhone during the load test | Assumed |
| Downtime | At most 24 hours at a time, at any time of day | The record of when the list could not be reached | Assumed |
| Personal data | Name, work email address and tasks, and nothing else that describes a person. See Assumptions for records of actions | A look at everything that is saved | 00-answers.md, "Nothing else about people." |
| Kept for | A leaver's tasks and details are deleted after 30 days | A test with a clock that is set 30 days ahead, then a look at what is saved | 00-answers.md, "deleted after 30 days" |
| Laws | German and EU data protection law (GDPR) | A look at what is saved, who sees it and when it is deleted | 00-answers.md, "All of us work in Germany." |
| Devices and browsers | Current Chrome on laptops and current Safari on iPhones | Every screen tried on both | 00-answers.md, "We use Chrome on our laptops and Safari on iPhones." |

## Assumptions
- Growth: up to 1,000 tasks for each person after 2 years. Your answer did not give a number of tasks, so the suggestion counts.
- Speed: the list opens within 2 seconds, and an action finishes within 1 second. You accepted the suggestion.
- Downtime: up to 24 hours at a time. You accepted the suggestion.
- Admin: you alone are the admin at the start. Your answer did not say who is in charge, so the suggestion counts.
- Records of actions: besides name, email address and tasks, the list records who signed in and who changed access or personal details, and it keeps problem reports that people send. Every product with sign-in has these. Please check this against "nothing else about people".
- A leaver's past entries in that record stay, but no longer show the name or email address after 30 days. Your answer did not say this, so the suggestion counts.
- No money is taken, and no other program is connected apart from your company's email service. Your answer did not say this, so the suggestion counts.
- No rules of a particular trade apply.
- The list needs internet.

## Requirements

### REQ-1: Add a task
A person adds a task to their own list. A task has a text of at most 200 characters and can have a due date.
- Source: 00-request.md, "I add a task"
- Source: 00-answers.md, "A task has a text of at most 200 characters, and can have a due date."
- Suggested: the due date can be any day, past days included, and is shown like 31.12.2026
- Suggested: a task's text and due date can't be changed later; the person deletes the task and adds it again
- Screen: yes
- REQ-1.a: Given an open list, when the person adds "Order paper" with a due date, then it appears at the top of the open tasks with that date.
- REQ-1.b: Given an empty text or a text of 201 characters, when the person tries to add it, then no task is added, and a message next to the field says what to change.
- REQ-1.c: Given a lost connection, when the person adds a task, then the text stays in the field, and the page says that it was not saved.

### REQ-2: Each list is private
Each person sees and changes only their own tasks. This counts for the admin too.
- Source: 00-answers.md, "Each of them has their own list, and nobody sees the list of someone else."
- Screen: yes
- REQ-2.a: Given two people with tasks, when one opens the list or searches it, then only their own tasks appear.
- REQ-2.b: Given the admin, or a person with any role, when they try to open or change another person's task by its address, then it is refused, and nothing of the task is shown.

### REQ-3: Tick off a task
A person ticks off a task when it is done. The ticked task moves to the bottom of the list.
- Source: 00-request.md, "tick it off when it's done"
- Source: 00-answers.md, "Ticked tasks move to the bottom of the list"
- Suggested: among the ticked tasks, the one ticked last stands first
- Screen: yes
- REQ-3.a: Given three open tasks, when the person ticks the top one, then it is shown as done and stands below the open tasks.
- REQ-3.b: Given a lost connection, when the person ticks a task, then it stays open, and the page says that the change was not saved.

### REQ-4: Untick a task
A person can untick a ticked task. It is then open again.
- Source: 00-answers.md, "can be unticked"
- Suggested: it goes back to its old place among the open tasks, by the time it was added
- Screen: yes
- REQ-4.a: Given a ticked task, when the person unticks it, then it stands among the open tasks again, at its old place.
- REQ-4.b: Given a task that was unticked in another window, when the person unticks it again, then it stays open and appears once.

### REQ-5: Delete a task
A person deletes a task of their own, open or ticked. It goes at once.
- Source: 00-request.md, "and delete it"
- Screen: yes
- REQ-5.a: Given a task, when the person deletes it, then it leaves the list, and the page shows that it was deleted.
- REQ-5.b: Given a task that was already deleted in another window, when the person deletes it again, then the page says that it is gone, and no other task changes.

### REQ-6: Bring a deleted task back
A deleted task can be brought back for 10 seconds.
- Source: 00-answers.md, "A deleted task can be brought back for 10 seconds."
- Suggested: after the 10 seconds it is gone for good, also when the person left the page in between
- Screen: yes
- REQ-6.a: Given a task deleted 5 seconds ago, when the person chooses "Undo", then it is back with its text, due date, tick and place.
- REQ-6.b: Given a task deleted more than 10 seconds ago, when the person looks at the list, then there is no way to bring it back.

### REQ-7: The list page
After signing in, a person sees their own tasks, newest open task at the top and ticked tasks at the bottom.
- Source: 00-answers.md, "Ticked tasks move to the bottom of the list"
- Suggested: newest open tasks stand at the top
- Suggested: the views "All", "Open" and "Done" stand above the list, each with its number of tasks
- Suggested: the list can be searched by text, filtered by due date, and sorted by date added, due date or text; ticked tasks stay at the bottom in each order
- Suggested: 50 tasks on a page, with the total number shown
- Screen: yes
- REQ-7.a: Given 120 tasks, when the person opens the list, then 50 stand on the first page, newest open first, and the total of 120 is shown.
- REQ-7.b: Given no tasks, when the person opens the list, then it says that tasks will appear here and how to add the first one.
- REQ-7.c: Given a search that matches no task, when it runs, then the page says so and offers to clear the search.

### REQ-9: Screens on laptop and iPhone
The list works on laptops and iPhones, with a menu that holds the pages the person may use and an account menu with "Sign out".
- Source: 00-answers.md, "We use Chrome on our laptops and Safari on iPhones."
- Suggested: the menu is at the side on a laptop and at the bottom on an iPhone, and the account menu opens from the person's name at the top right
- Screen: yes
- REQ-9.a: Given an iPhone, when a person adds, ticks, unticks and deletes a task, then each works without scrolling sideways, and each button is at least 44 pixels high.
- REQ-9.b: Given a member without admin permissions, when they look at the menu, then no admin page is shown.
- REQ-9.c: Given a signed-in person, when they choose "Sign out" in the account menu and go back in the browser, then no task is shown.

### REQ-10: Join by invitation
People join only by an invitation from the admin.
- Source: 00-answers.md, "Only the 12 people of my own team use it."
- Standard: S-12
- Suggested: the admin gives a name and work email address; the link works once, for 7 days, and the admin can send it again
- Suggested: the name and address of an invitation that nobody used are deleted 30 days after the link ended
- Screen: yes
- REQ-10.a: Given an invitation sent 1 day ago, when the person opens it and sets a password, then they are a member and see their empty list.
- REQ-10.b: Given a link that is older than 7 days or was used, when somebody opens it, then it says that it no longer works, and no account is made.
- REQ-10.c: Given somebody without an invitation, when they look at the sign-in page, then there is no way to join.
- REQ-10.d: Given an address that already has an account, when the admin invites it, then no second account is made, and the page says why.

### REQ-11: Sign in
A person signs in with their work email address and password.
- Source: 00-answers.md, "Each of them has their own list, and nobody sees the list of someone else."
- Suggested: a password has at least 12 characters
- Suggested: a person stays signed in on a device for 30 days
- Screen: yes
- REQ-11.a: Given a member with the right address and password, when they sign in, then they see their own list.
- REQ-11.b: Given a wrong password or an unknown address, when somebody tries to sign in, then the answer is the same in both cases, and no task is shown.

### REQ-12: A forgotten password
A person who forgot the password asks for a link by email. The link works once, for a short time.
- Standard: S-13
- Suggested: the link works for 30 minutes
- Screen: yes
- REQ-12.a: Given a member's address, when they ask for a link and open it within 30 minutes, then they set a new password.
- REQ-12.b: Given a used or older link, when somebody opens it, then it says that it no longer works.
- REQ-12.c: Given an unknown address, when somebody asks for a link, then the page answers as for a known one.

### REQ-13: Wrong tries in a row
Signing in to an account waits after wrong tries in a row, also for the second step and its codes.
- Standard: S-72
- Suggested: after 5 wrong tries, signing in waits for 15 minutes
- Screen: yes
- REQ-13.a: Given 5 wrong passwords in a row, when the right one is entered next, then it is refused, and after 15 minutes it works.
- REQ-13.b: Given 5 wrong second-step codes or recovery codes in a row, when the right one is entered next, then it is refused, and after 15 minutes it works.

### REQ-14: A second step to sign in
The admin needs a second step to sign in. All others can switch it on.
- Standard: S-14
- Suggested: the second step is a code from an authenticator app on the phone
- Screen: yes
- REQ-14.a: Given an admin without a second step, when they sign in, then they must set it up before they reach any admin page.
- REQ-14.b: Given a member, when they switch the second step on, then their next sign-in asks for the code, and a wrong code is refused.

### REQ-15: A lost phone
Recovery codes or the admin help a person who lost the phone for the second step.
- Standard: S-15
- Suggested: a person gets 10 codes, each works once
- Screen: yes
- REQ-15.a: Given a lost phone, when the person enters an unused recovery code, then they are signed in, and that code does not work again.
- REQ-15.b: Given a member without phone and codes, when the admin resets their second step, then they sign in with their password and can set it up again.

### REQ-16: Told about changes
People are told by email when their password or email address changes, also at the old address.
- Standard: S-16
- Source: 00-answers.md, "Yes, only these, by email"
- Screen: no
- REQ-16.a: Given a changed password, when it is saved, then the person gets a notice at their address.
- REQ-16.b: Given a changed email address, when the new one is confirmed, then a notice goes to the old address and to the new one.

### REQ-17: Change the email address
People can change their email address. The new one counts once it is confirmed.
- Standard: S-17
- Suggested: the notice to the new address holds the confirmation link, so that no further kind of email is sent
- Suggested: the link works once, for 24 hours
- Screen: yes
- REQ-17.a: Given a new address, when the person opens the link within 24 hours, then they sign in with the new address from then on.
- REQ-17.b: Given a link that was not opened, or an address that another account has, when the person signs in, then the old address still counts.

### REQ-18: The person's own profile
Each person has a profile with their name, email address, password and second step.
- Source: 00-answers.md, "It keeps each person's name and work email address, and their tasks."
- Suggested: the first letters of the name stand where a photo would be
- Screen: yes
- REQ-18.a: Given a signed-in person, when they change their name, then the new name shows at the top right.
- REQ-18.b: Given an empty name, when they save, then the old name stays, and a message next to the field says why.

### REQ-19: Close an account or remove a person
A person can close their account, and the admin can remove a person who leaves the team. It says before what goes, what stays and why.
- Standard: S-18
- Source: 00-answers.md, "When somebody leaves the team"
- Suggested: the person can't sign in from that moment, and it can't be taken back
- Screen: yes
- REQ-19.a: Given a member, when the admin chooses to remove them, then the page asks first and says that name, email address and tasks are deleted after 30 days, and that record entries stay without them.
- REQ-19.b: Given a removed person, when they try to sign in or use a page that is still open, then it is refused.

### REQ-20: Deleted after 30 days
A leaver's tasks and details are deleted 30 days after they leave. Nobody gets their tasks.
- Source: 00-answers.md, "No, nobody gets them."
- Source: 00-answers.md, "When somebody leaves the team, their tasks and their details are deleted after 30 days."
- Suggested: leaving means the day the account is closed or the person is removed
- Screen: no
- REQ-20.a: Given a person who left 30 days ago, when the deletion has run, then their name, email address, tasks and problem reports are gone, and their record entries show neither name nor address.
- REQ-20.b: Given a person who left 29 days ago, when anybody else uses the list, then none of that person's tasks can be seen by them.

### REQ-21: The list of permissions
The list of features names each action as a permission, such as see, add, change and delete.
- Standard: S-21
- Suggested: no permission exists for seeing or changing another person's tasks
- Screen: yes
- REQ-21.a: Given the list of permissions, when it is compared with the product, then each action of the product has one.
- REQ-21.b: Given all permissions ticked for one role, when a person with it uses the list, then they still see only their own tasks.

### REQ-22: Roles
The admin makes, changes and removes roles by ticking permissions.
- Standard: S-61
- Suggested: the list starts with the roles "Admin" and "Member"
- Screen: yes
- REQ-22.a: Given a new role with chosen permissions, when a person who has only this role uses the list, then they can do exactly that.
- REQ-22.b: Given a role that people still have, when the admin removes it, then the page asks first and says who loses it.

### REQ-23: Groups
The admin puts people into groups and gives a role to a person or to a group.
- Standard: S-62
- Screen: yes
- REQ-23.a: Given a person with one role directly and another through a group, when they use the list, then they can do what both roles allow.
- REQ-23.b: Given a person taken out of a group, when they use the list, then the group's role no longer counts for them.

### REQ-24: Permissions come through roles only
People get permissions through roles only, and each action asks for a permission.
- Standard: S-63
- Screen: no
- REQ-24.a: Given a role that lacks a permission, when its holder tries that action, then it is refused.
- REQ-24.b: Given a person without any role, when they try any action, then it is refused.

### REQ-25: Changes to roles count at once
A change to a role or a group counts at once for everybody who has it.
- Standard: S-64
- Screen: no
- REQ-25.a: Given a signed-in person, when a permission is taken from their role, then their next click that needs it is refused.
- REQ-25.b: Given a signed-in person, when their group gets a new role, then their next page shows what that role allows.

### REQ-26: Somebody is always in charge
The last admin can't be removed and can't lock themselves out.
- Standard: S-22
- Screen: yes
- REQ-26.a: Given one admin, when they try to close their account or give up the Admin role, then it is refused, and the page says to make another admin first.
- REQ-26.b: Given two admins who each try to remove the other at the same moment, when both are handled, then one admin remains.

### REQ-27: Daily changes without a developer
The admin changes people, roles, groups and settings in the product itself.
- Standard: S-25
- Screen: yes
- REQ-27.a: Given the admin, when they change a person's name or a setting, then it counts without a developer.
- REQ-27.b: Given a member, when they try to open the settings, then it is refused.

### REQ-28: Logo, languages and parts
The admin sets the logo and the languages, and switches parts of the product on and off.
- Standard: S-73, S-49
- Source: 00-answers.md, "Yes, a picture that I upload"
- Suggested: English is the only language at the start
- Suggested: the part that can be switched off is the due date; dates already saved come back when it is switched on
- Suggested: the logo is a PNG file of at most 1 MB
- Screen: yes
- REQ-28.a: Given a new logo, when the admin saves it, then everybody sees it.
- REQ-28.b: Given the due date switched off, when a person opens the list, then no due date field, date, filter or sorting is shown.
- REQ-28.c: Given a file that is not a PNG, is larger than 1 MB or is harmful, when the admin uploads it as the logo, then it is refused with the reason, and the old logo stays.
- REQ-28.d: Given English as the only language, when the admin tries to switch it off, then it stays on, and the page says why.

### REQ-29: The admin's overview
The admin has a page that shows how the list is going, without anything from anybody's tasks.
- Source: 00-answers.md, "Only the 12 people of my own team use it."
- Suggested: it shows the number of members, of open invitations, of emails that failed and of problem reports, each with its change against the 30 days before
- Suggested: a chart shows the sign-ins on each day, for 7, 30 or 90 days
- Suggested: a list shows what needs the admin, such as a failed email, with the way to act on it
- Suggested: the admin lands on their own list and opens this page from the menu
- Screen: yes
- REQ-29.a: Given 12 members, when the admin opens the page, then it shows 12 and no task text and no count of anybody's tasks.
- REQ-29.b: Given nothing that needs the admin, when they open the page, then the list says that nothing is waiting.

### REQ-30: The admin's list of people
The admin sees the people with name, email address, roles and state.
- Source: 00-answers.md, "Only the 12 people of my own team use it."
- Suggested: states are "Invited", "Active" and "Left"; the list can be searched, filtered by state and role, and sorted, 50 on a page, with the total
- Screen: yes
- REQ-30.a: Given 12 members, when the admin searches for a name, then that person appears with their role and state.
- REQ-30.b: Given a search that matches nobody, when it runs, then the page offers to clear it.

### REQ-31: A record of who did what
The list records who did what and when for access and personal data. The admin can search it, and nobody can change it.
- Standard: S-29
- Suggested: adding, ticking and deleting your own tasks is not recorded, because nobody sees another person's list
- Suggested: entries are kept as long as the list is in use
- Screen: yes
- REQ-31.a: Given a sign-in, an invitation, a removal, a change of a role, group, name, email address, password or second step, when it happens, then there is an entry with who, what and when.
- REQ-31.b: Given any person, the admin included, when they try to change or delete an entry, then it is not possible.
- REQ-31.c: Given a member without the permission, when they try to open the record, then it is refused.

### REQ-32: Record and monitoring run on their own
The record of actions and the monitoring are services of their own. The other parts hand them their entries through a queue and go on at once.
- Standard: S-65
- Screen: no
- REQ-32.a: Given a stopped record service, when people add tasks and sign in, then everything goes on without waiting.
- REQ-32.b: Given entries made while it was stopped, when it runs again, then each one is there.

### REQ-33: Restore after a breakdown
After a breakdown at most 24 hours of work are lost, and the list runs again within 24 hours.
- Standard: S-48
- Source: 00-answers.md, "At most 24 hours of work lost, running again within 24 hours"
- Suggested: backup copies are kept for 30 days, and people whose data was already deleted are deleted again after a restore
- Screen: no
- REQ-33.a: Given a backup, when it is restored in a test, then the list runs within 24 hours and misses at most the last 24 hours of work.
- REQ-33.b: Given a restore to a day before a leaver's data was deleted, when the list runs again, then that data is deleted again before anybody can sign in.

### REQ-34: Say that something is wrong
Each page has a way to report that something is wrong. The page and the time go along.
- Standard: S-56
- Suggested: reports appear in a list for the admin, newest first, with search and 50 on a page; no email is sent for them
- Screen: yes
- REQ-34.a: Given a person on a page, when they send a report, then the admin sees their words, name, the page and the time, and no task.
- REQ-34.b: Given an empty report or a lost connection, when they send it, then it is not sent, their words stay, and the page says why.

### REQ-35: Emails that failed
A page shows the admin which emails failed or wait, why, and offers "Try again".
- Standard: S-26
- Screen: yes
- REQ-35.a: Given an email service that doesn't answer, when an invitation is sent, then the page shows it with the reason, and "Try again" sends it once the service answers.
- REQ-35.b: Given no failed or waiting email, when the admin opens the page, then it says that nothing is waiting.

### REQ-36: The list of messages
One list names each message the product sends: its text, who gets it, when, and which way it goes.
- Standard: S-31
- Source: 00-answers.md, "Yes, only these, by email"
- Screen: yes
- REQ-36.a: Given the list of messages, when each line is tried, then an invitation, a password link or a change notice arrives by email as described.
- REQ-36.b: Given any other event, such as a task whose due date has come, when it happens, then no message is sent.

### REQ-37: Sender and replies
Emails arrive under the name "To-do list", and replies go to you.
- Standard: S-33
- Source: 00-answers.md, "replies go to you"
- Screen: no
- REQ-37.a: Given an email from the list, when it is looked at in a real mailbox, then the sender is "To-do list".
- REQ-37.b: Given a reply to such an email, when it is sent, then it reaches the admin's mailbox.

### REQ-38: Set up the email service
Email goes through a connector. The admin sets up the provider, its keys and the sender in the product, starting with your company's email service.
- Standard: S-66
- Source: 00-answers.md, "The one your company already has, under its contract"
- Screen: yes
- REQ-38.a: Given a second provider set up in the product, when the admin switches to it, then a test message goes out through it without a new release.
- REQ-38.b: Given a wrong key, when the admin sends a test message, then the page says why it failed, and the saved key is not shown in full.

### REQ-39: The list of services
One list names each service of others: what for, what it gets to know, what it costs and who has the contract.
- Standard: S-53
- Screen: yes
- REQ-39.a: Given the list, when it is compared with what the running product calls, then each service stands in it with the four facts.
- REQ-39.b: Given a member without the permission, when they try to open the list, then it is refused.

### REQ-40: The first task without help
A new person gets their first task into the list without help.
- Standard: S-55
- Screen: yes
- REQ-40.a: Given somebody who never saw the list, when they open their invitation, then they set a password and add a task without asking anybody.
- REQ-40.b: Given a new, empty list, when it opens, then it shows where to type the first task.

### REQ-41: Names and times of any country
Names of any country fit in, and everybody sees times in their own time zone.
- Standard: S-60
- Screen: yes
- REQ-41.a: Given a name with umlauts, accents or letters of another alphabet, when it is saved, then it shows exactly as typed.
- REQ-41.b: Given people in three countries, when each looks at the same record entry, then each sees its time in their own time zone.
- REQ-41.c: Given a task with a due date, when it is seen from another time zone, then the day stays the same.

## Standard
| Point | Settled | From |
| --- | --- | --- |
| S-1 | The people of your own team only, and no money is taken | 00-answers.md, "Only the 12 people of my own team use it." |
| S-23 | Taken out | 00-answers.md, "No, nobody gets them." |
| S-24 | Doesn't apply: there are no approvals, and nobody may see or work on another person's list | 00-answers.md, "nobody sees the list of someone else" |
| S-27 | Later | 00-answers.md, "None of these for now" |
| S-28 | Doesn't apply: it would show one person's list to another, which you ruled out | 00-answers.md, "nobody sees the list of someone else" |
| S-30 | Later | 00-answers.md, "None of these for now" |
| S-32 | Doesn't apply: the only emails are the invitation, the password link and the change notices, which the account needs | 00-answers.md, "Yes, only these, by email" |
| S-34 | Doesn't apply: no advertising is sent | 00-answers.md, "Yes, only these, by email" |
| S-35 | Email only | 00-answers.md, "Yes, only these, by email" |
| S-36 | Doesn't apply: there is no news and there are no reminders to collect | 00-answers.md, "No reminders and no shared lists for now." |
| S-47 | 12 people now, all at the same moment, and 30 next year | 00-answers.md, "Next year we may be 30 people." |
| S-50 | Later | 00-answers.md, "None of these for now" |
| S-51 | Later | 00-answers.md, "None of these for now" |
| S-52 | Later | 00-answers.md, "None of these for now" |
| S-54 | Later | 00-answers.md, "None of these for now" |
| S-57 | You help, by email, within 2 working days | 00-answers.md, "You, by email, within 2 working days" |
| S-58 | Later | 00-answers.md, "None of these for now" |
| S-59 | English only, and you check the words | 00-answers.md, "English only, and I check the words" |
| S-69 | Later | 00-answers.md, "None of these for now" |
| S-70 | Later | 00-answers.md, "None of these for now" |
| S-71 | No chat bot | 00-answers.md, "9: Take your suggestion." |
| S-74 | No other system apart from the email service | Assumed |

## Out of scope
- Seeing or sharing another person's list, also for the admin.
- Passing a leaver's tasks to a colleague.
- Reminders, and any email other than the invitation, the password link and the change notices.
- Changing the text or due date of a task.
- Working without internet.
- Taking money, taking files from people other than the logo, and connecting a calendar or another program.
- A profile photo: you said nothing else is kept about people.
- A list of the devices that are signed in: it would keep more about people.
- A bell with notifications: nothing in a private list is done by somebody else, so there is nothing to announce.

## Later
- A notice from the admin to everybody.
- What was changed on a task, before and after.
- Bringing in tasks from Excel.
- Saving a task list as a file.
- Bringing a deleted task back for 30 days.
- Other programs reading and adding tasks.
- A page with what is new and whether the list is running, a short tour, and help pages with a search.
- Taking back the removal of a person within the 30 days.
