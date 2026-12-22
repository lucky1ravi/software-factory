# Choose a new password by yourself

## Goal
Customers, staff and admins of smart-queue who forgot their password choose a new one themselves, with a link sent by email. Today they are locked out and nobody can help them. It has to be safe, because hospitals use the app.

## Users
- Customer: asks for a link and chooses a new password.
- Staff: does the same, with the same steps.
- Organization admin: does the same for their own account, and gets an email when a staff password in their organization was changed with a link.
- Whoever runs the app: switches email on before this is used, and sees recorded sending failures.

## Requirements

### REQ-1: Ask for a link
A customer, staff member or admin who forgot their password enters their email address and gets an email with a link to choose a new one. The steps are the same for everyone, and nobody has to approve them.
- Source: 00-request.md, "Let them choose a new password by themselves, with a link that we send by email. Staff and admins need this too."
- Source: 00-answers.md, "The same steps for everyone, without approval."
- Suggested: people start this from the login page; an empty or incomplete email address is refused with a reason
- Screen: yes
- REQ-1.a: Given an active customer account, when its owner enters its address, then one email with a link goes to that address, and the page says "If this address has an account, we have sent a link".
- REQ-1.b: Given an active staff account and an active admin account, when each owner enters their address, then each gets a link with the same steps, and nobody is asked for approval.
- REQ-1.c: Given the page to ask for a link, when someone sends it empty or enters "anna@", then no email is sent, and the page says that the address isn't valid.

### REQ-2: Don't show who has an account
If no account has the entered address, the page shows the same message as always, and no email is sent. Nobody can find out who has an account.
- Source: 00-answers.md, "No email is sent, so nobody can find out who has an account."
- Source: 00-request.md, "It has to be safe, because hospitals use it."
- Screen: yes
- REQ-2.a: Given an address without an account, when someone asks for a link, then the page says "If this address has an account, we have sent a link", and no email is sent.
- REQ-2.b: Given one address with an account and one without, when someone asks for a link for each, then both pages show the same text.

### REQ-3: Keep deactivated accounts closed
Someone with a deactivated account can't use this. They see the same message and get no email, and the account stays deactivated.
- Source: 00-answers.md, "They see the same message, get no email, and the account stays deactivated."
- Suggested: a link that was sent before the account was deactivated stops working
- Screen: yes
- REQ-3.a: Given a deactivated account, when someone asks for a link for its address, then the page says "If this address has an account, we have sent a link", no email is sent, and the account stays deactivated.
- REQ-3.b: Given an account that was deactivated after its link was sent, when the person opens the link within 60 minutes, then they can't change the password, and the account stays deactivated.

### REQ-4: Limit the links for each address
At most 5 links per hour can be requested for one email address.
- Source: 00-answers.md, "5 per hour for each address"
- Suggested: from the 6th request within 60 minutes, the page shows the same message, no email is sent, and the last link sent keeps working
- Screen: yes
- REQ-4.a: Given 4 requests for an address with an active account in the last 60 minutes, when someone asks again, then the 5th email is sent.
- REQ-4.b: Given 5 requests for an address in the last 60 minutes, when someone asks again, then no email is sent, the page shows the same message, and the last link sent still works until it expires.
- REQ-4.c: Given 5 requests for one address in the last 60 minutes, when someone asks for a link for another address with an active account, then that email is sent.
- REQ-4.d: Given 5 requests for an address, when 60 minutes have passed since the first of them and someone asks again, then an email is sent.

### REQ-5: Let a link expire
A link works for 60 minutes and for one password change. An expired or used link changes nothing, and the page says to ask for a new one.
- Source: 00-answers.md, "yes, but 60 minutes"
- Source: 00-answers.md, "for one password change"
- Source: 00-answers.md, "An expired, used or replaced link changes nothing, and the page says to ask for a new one."
- Suggested: the 60 minutes start when the link is requested, and the new password must be saved before they end
- Screen: yes
- REQ-5.a: Given a link requested 59 minutes ago, when the person saves a valid new password with it, then the password is changed.
- REQ-5.b: Given a link requested 90 minutes ago, when the person saves a valid new password with it, then the password stays the same, and the page says to ask for a new link.
- REQ-5.c: Given a link that was already used for a password change, when someone opens it again, then the password stays the same, and the page says to ask for a new link.
- REQ-5.d: Given a page opened from a link 50 minutes after the request, when the person saves a new password 61 minutes after the request, then the password stays the same, and the page says to ask for a new link.

### REQ-6: Replace older links
A newer link makes all older links for the same account invalid.
- Source: 00-answers.md, "A newer link makes older ones invalid."
- Screen: yes
- REQ-6.a: Given two links requested for one account 5 minutes apart, when the person opens the newer one, then they can change the password with it.
- REQ-6.b: Given the same two links, when someone opens the older one, then the password stays the same, and the page says to ask for a new link.

### REQ-7: Choose the new password
With a working link, the person types the new password twice. It must follow the same rules as at registration today. If it's refused, the page says why, and the link still works.
- Source: 00-answers.md, "The same rules as at registration today, typed twice. If it's refused, the page says why, and the link still works."
- Screen: yes
- REQ-7.a: Given a working link, when the person types the same valid password twice and saves it, then they can log in with the new password, and no longer with the old one.
- REQ-7.b: Given a working link, when the two passwords differ, then the password stays the same, the page says that they differ, and the person can try again with the same link.
- REQ-7.c: Given a working link, when the password breaks a registration rule, then the password stays the same, the page names the rule, and the person can try again with the same link.

### REQ-8: Log out all devices
When a password is changed with a link, all devices that are logged in to this account are logged out at once. The person logs in with the new password.
- Source: 00-answers.md, "All of them are logged out at once, and the person logs in with the new password."
- Suggested: this includes the device on which the password was changed
- Screen: yes
- REQ-8.a: Given an account that is logged in on two devices, when its password is changed with a link, then the next action on each device leads to the login page and isn't carried out.
- REQ-8.b: Given a password that was just changed with a link, when the person continues on the same device, then they have to log in with the new password.
- REQ-8.c: Given an account that is logged in on one device, when a new password is refused, then that device stays logged in.

### REQ-9: Keep the place of a staff member's customer
If a staff member is logged out because their password was changed with a link, their current customer keeps their place in the queue.
- Source: 00-answers.md, "A staff member's current customer keeps their place in the queue."
- Suggested: the customer goes back to waiting at the same place, as when a staff member is deactivated today
- Screen: yes
- REQ-9.a: Given a staff member who is serving token A-57, when their password is changed with a link, then A-57 is waiting again at the same place in the queue.
- REQ-9.b: Given a staff member without a current customer, when their password is changed with a link, then the order of the queue doesn't change.

### REQ-10: Tell the owner
When a password was changed with a link, the owner of the account gets an email about it.
- Source: 00-answers.md, "The owner of the account gets an email."
- Suggested: one email for each change, sent within 1 minute, without the password; if it can't be sent, the new password still counts
- Screen: no
- REQ-10.a: Given a customer, staff or admin account, when its password is changed with a link, then its owner gets one email within 1 minute that says so and doesn't contain the password.
- REQ-10.b: Given a working link, when the new password is refused, then no such email is sent.
- REQ-10.c: Given that sending this email fails, when the password was changed with a link, then the new password works, and the failure is recorded for whoever runs the app.

### REQ-12: Say when email is off
While email is switched off, the page says that a reset by email isn't available. Whoever runs the app switches email on before this is used.
- Source: 00-answers.md, "They switch it on before this is used. While it's off, the page says that a reset by email isn't available."
- Screen: yes
- REQ-12.a: Given that email is off, when someone opens the page to ask for a link, then it says that a reset by email isn't available, and no link can be requested.
- REQ-12.b: Given that email is on, when someone opens the page to ask for a link, then they can enter their address, and the page doesn't show that text.

### REQ-13: Record failed emails
If sending a link fails, the page shows the usual message, the failure is recorded for whoever runs the app, and the person can ask again.
- Source: 00-answers.md, "If sending fails, the page shows the usual message, the failure is recorded for whoever runs the app, and the person can ask again."
- Suggested: the record holds the time and the reason, but never the link; a failed email counts towards the 5 per hour
- Screen: yes
- REQ-13.a: Given that sending fails, when someone asks for a link for an active account, then the page says "If this address has an account, we have sent a link", and the time and reason of the failure are recorded without the link.
- REQ-13.b: Given that the first email failed and sending works again, when the person asks a second time, then they get an email with a working link.

### REQ-14: Tell the admin about staff
When a staff member's password was changed with a link, the admin of that staff member's own organization gets an email about it. No admin gets one for a customer.
- Source: 00-answers.md, "For staff, the organization admin gets one too."
- Suggested: one email for each change, sent within 1 minute, with the staff member's name but without the password; if it can't be sent, the new password still counts, and the failure is recorded for whoever runs the app
- Screen: no
- REQ-14.a: Given a staff member of an organization, when their password is changed with a link, then the admin of that organization gets one email within 1 minute that names the staff member and doesn't contain the password.
- REQ-14.b: Given two organizations, when the password of a staff member of the first one is changed with a link, then the admin of the second one gets no email.
- REQ-14.c: Given a customer account, when its password is changed with a link, then no organization admin gets an email about it.
- REQ-14.d: Given a staff member with a working link, when the new password is refused, then the admin gets no email.
- REQ-14.e: Given that sending the email to the admin fails, when a staff password was changed with a link, then the new password works, and the failure is recorded for whoever runs the app.

## Must stay the same
- The normal password change for people who are logged in, which doesn't end open sessions.
- Login with an existing password, for customers, staff and admins.
- The password rules at registration.
- Deactivating a staff member ends their session at once, and their customer goes back to the same place in the queue.
- Tokens and appointments of a customer who is logged out by a password change.
- Walk-in customers and the display board work without an account or a login.

## Out of scope
- Help for people who can't open their mailbox or registered a wrong address.
- Confirming email addresses.
- A limit on wrong passwords at login.
- Reset by SMS.

## Later
- Log out all devices after a normal password change too.

## Changes
- REQ-5: REQ-5.b now says that a link requested 90 minutes ago changes nothing, and that the page says to ask for a new link.
- Requirements: added REQ-14, an email to the admin of the staff member's own organization, with checks that no other organization's admin gets it and that it isn't sent for customers. "Users" now mentions this email. The number 11 is skipped, because numbers aren't used again.
- REQ-2: not changed. The review's suggestion about the response time (issue 3) wasn't among the points to correct, so it's still open.
