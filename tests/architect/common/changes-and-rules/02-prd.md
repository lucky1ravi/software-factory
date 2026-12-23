# React to changes, and let companies differ

## Goal
What happens in one part of PropertyOS always has its effect in the others. And each company works with its own rules, without waiting for a new version.

## Users
- Company administrator: changes the rules of their company.
- Platform administrator: sets the rules that every company starts with.
- Staff: work with the rules and steps of their company.

## Requirements

### REQ-1: Pass on every change
When something important happens in one service, the others that need to know hear about it.
- Source: 00-request.md, "a lease started and the deposit was never opened"
- Screen: no
- REQ-1.a: Given a lease that starts, when 1 minute has passed, then its deposit is open.
- REQ-1.b: Given a finished repair, when 1 minute has passed, then its cost is an expense of the property.
- REQ-1.c: Given that billing is down for 2 hours, when it's back, then it opens the deposits of all leases that started in the meantime.
- REQ-1.d: Given a change that couldn't be saved, when the others are asked, then none of them heard about it.
- REQ-1.e: Given a lease that starts, when billing hears about it twice, then there is one deposit.

### REQ-2: Find changes that failed
If a service can't work with a change, the others go on, and our team can find it and repeat it.
- Source: 00-request.md, "we need to see what got stuck"
- Screen: no
- REQ-2.a: Given one change with an error in it, when the next one comes, then the next one is handled as usual.

### REQ-3: Let each company have its own rules
A company administrator can change the late fee, the limits for approvals, the hours for notifications and about 40 other rules of their company.
- Source: 00-request.md, "every company wants something else"
- Screen: yes
- REQ-3.a: Given a new late fee, when the administrator saves it, then it counts within 1 minute, without a new version of the app.
- REQ-3.b: Given a rule that the company never changed, when the platform administrator changes the start value for everyone, then this company gets the new value.
- REQ-3.c: Given a late fee above what the law of the state allows, when the administrator saves it, then it's refused.
- REQ-3.d: Given a wrong change from yesterday, when the administrator goes back to the version before, then the old rules count again, and the audit log shows both changes.

### REQ-4: Let each company have its own steps
The steps of a lease and of a repair can differ from company to company.
- Source: 00-request.md, "one of them wants a second check before a repair starts"
- Screen: yes
- REQ-4.a: Given a company with an extra step "Second check", when a repair is approved, then it goes to "Second check" there, and starts directly in all other companies.
- REQ-4.b: Given a person without the right to approve, when they open a repair, then they don't see the button for it.

## Must stay the same
- Late fees and deposits that were already calculated.

## Out of scope
- A screen to draw the steps.
- Rules for a single property.

## Later
- None
