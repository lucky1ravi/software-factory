# Owner approval for expensive repairs

## Goal
Owners say yes or no to an expensive repair before the work is done, because they are angry about expensive repairs that nobody asked them about. When a repair gets really expensive, a manager looks at it as well.

## Users
- Owner: approves or refuses expensive repairs in their own properties.
- Property manager: looks at the most expensive repairs, and gets a reminder when an owner doesn't answer.
- Company staff who handle repairs: enter estimates and final costs, mark emergencies, and schedule vendors once that is allowed.
- Company administrator: sets the two amounts for the company.
- Resident: sees the owner's reason when their repair is refused.

## Requirements

### REQ-1: Set the two amounts
Every company sets its own two amounts: one above which the owner must approve, and one above which a manager must look as well. They start at US$500 for the owner and US$2,000 for the manager.
- Source: 00-answers.md, "Every company sets both amounts itself. They start at US$500 for the owner and US$2,000 for the manager."
- Suggested: only the company administrator can change the amounts
- Suggested: the manager's amount can't be lower than the owner's amount
- Suggested: a changed amount counts for estimates saved after the change; repairs that are already waiting keep waiting
- Screen: yes
- REQ-1.a: Given a company on any plan that never changed the amounts, when its administrator opens them, then they see US$500 for the owner and US$2,000 for the manager.
- REQ-1.b: Given an owner's amount of US$500, when the administrator changes it to US$800 and staff then save an estimate of US$700, then that repair needs no approval.
- REQ-1.c: Given an owner's amount of US$500, when the administrator enters a negative amount, text, or a manager's amount of US$400, then nothing is saved, and the page says why.
- REQ-1.d: Given a property manager, when they try to change an amount, then it is refused, and the amount stays the same.
- REQ-1.e: Given two companies, when one changes its amounts, then the other company's amounts stay the same.

### REQ-2: Ask the owner above the first amount
A repair with an estimate above the owner's amount needs the owner's yes.
- Source: 00-request.md, "Above a certain amount the owner has to say yes first."
- Suggested: the owner is asked as soon as staff save an estimate above the amount; an estimate of exactly the amount needs no approval
- Suggested: if staff change the estimate while the owner is being asked, the new estimate replaces the old one, and the 48 hours start again
- Suggested: if a property has more than one owner, the first answer counts for all of them
- Screen: yes
- REQ-2.a: Given an owner's amount of US$500, when staff save an estimate of US$501, then the repair waits for the owner's approval.
- REQ-2.b: Given an owner's amount of US$500, when staff save an estimate of US$500, then the repair needs no approval, and the owner isn't asked.
- REQ-2.c: Given a repair that waits with an estimate of US$900, when staff change the estimate to US$700, then the owner is asked about US$700 only, and can no longer answer the request for US$900.
- REQ-2.d: Given a repair that waits with an estimate of US$900, when staff change the estimate to US$400, then the repair no longer waits.

### REQ-3: Send the owner a message
The owner gets a message when a repair needs their approval.
- Source: 00-answers.md, "The owner gets a message and decides in the app"
- Suggested: the message arrives within 1 minute, always in the app, and by email or SMS if the owner's preferences say so, as with today's notifications
- Screen: yes
- REQ-3.a: Given an owner of a property, when a repair there starts to wait for approval, then the owner has a message in the app within 1 minute that leads to that repair.
- REQ-3.b: Given an owner who has turned off email and SMS, when a repair starts to wait, then the message is still in the app, and no email or SMS is sent.
- REQ-3.c: Given an owner of another property, when the repair starts to wait, then that owner gets no message.
- REQ-3.d: Given a repair that waits, when staff save the same estimate again without a change, then the owner gets no second message.

### REQ-4: Decide in the app
The owner says yes or no in the app, where they see the photos and the estimate of the repair.
- Source: 00-answers.md, "decides in the app, where they see the photos and the estimate"
- Suggested: only the owner can answer, and an answer can't be changed afterwards
- Suggested: staff who can see the repair see whether it is waiting, approved or refused, with the date and the reason; the vendor doesn't see this
- Screen: yes
- REQ-4.a: Given a repair with 3 photos and an estimate of US$900, when its owner opens the request, then they see the 3 photos and US$900, and can say yes or no.
- REQ-4.b: Given a repair without photos, when its owner opens the request, then the page says that there are no photos, and the owner can still answer.
- REQ-4.c: Given a repair that waits, when its owner says yes, then the repair shows "Approved" to the owner and the staff.
- REQ-4.d: Given a repair that the owner has already answered, when the owner answers again from a second open page, then the first answer stays, and the page shows it.
- REQ-4.e: Given a repair that waits, when a staff member, a resident, a vendor or the owner of another property tries to answer, then it is refused, and the repair still waits.
- REQ-4.f: Given an owner who loses the connection, when they send their answer, then the page says that it wasn't saved, and the repair still waits.

### REQ-5: No vendor scheduled before approval
Until a repair that needs approval is approved, nobody can schedule a vendor for it.
- Source: 00-answers.md, "Until it's approved, no vendor can be scheduled for the repair."
- Suggested: staff can still assign a vendor while the repair waits, but can't set a date
- Suggested: if staff raise an estimate after a yes, a new yes is needed only when it is more than 10% above the approved estimate
- Suggested: if a changed estimate makes a repair wait, a date in the future is removed; work that has started continues
- Screen: yes
- REQ-5.a: Given a repair that waits for approval, when staff try to schedule a vendor, then no date is saved, and the page says that the owner's approval is missing.
- REQ-5.b: Given a repair of US$900 that the owner has approved, when staff schedule a vendor, then the date is saved.
- REQ-5.c: Given an approved estimate of US$1,000, when staff raise it to US$1,100, then the approval stays.
- REQ-5.d: Given an approved estimate of US$1,000 and a visit tomorrow, when staff raise the estimate to US$1,101, then the repair waits for approval again, and the visit has no date.
- REQ-5.e: Given a repair with an estimate of US$300 and an owner's amount of US$500, when staff schedule a vendor, then it works without approval.

### REQ-6: A manager looks above the second amount
For a repair with an estimate above the manager's amount, a manager looks at it as well.
- Source: 00-request.md, "when it gets really expensive, a manager should look at it as well"
- Source: 00-answers.md, "US$2,000 for the manager"
- Suggested: "manager" means any property manager of the company; if the company has none, the company administrator does it
- Suggested: the manager confirms having looked, but can't refuse the repair; only the owner says yes or no
- Suggested: no vendor can be scheduled until a manager has confirmed, however long that takes
- Suggested: the managers and the owner are told at the same time, and can act in any order
- Screen: yes
- REQ-6.a: Given a manager's amount of US$2,000, when staff save an estimate of US$2,001, then the company's property managers get a message, and the repair shows that a manager must look at it.
- REQ-6.b: Given a manager's amount of US$2,000, when staff save an estimate of US$2,000, then only the owner is asked.
- REQ-6.c: Given a repair of US$3,000 that the owner has approved, when no manager has confirmed, then staff can't schedule a vendor, and the page says why.
- REQ-6.d: Given a repair of US$3,000 that a manager has confirmed, when the owner hasn't answered, then staff can't schedule a vendor.
- REQ-6.e: Given a repair of US$3,000, when two managers confirm it, then the first confirmation counts, and the second manager sees who has already looked.
- REQ-6.f: Given a leasing agent or a manager of another company, when they try to confirm, then it is refused.

### REQ-7: A no needs a reason
An owner who says no must give a reason.
- Source: 00-answers.md, "An owner who says no must give a reason."
- Suggested: after a no the repair stays open without a vendor being scheduled; staff can save a new estimate, and the owner is asked again if it is above the owner's amount
- Screen: yes
- REQ-7.a: Given a repair that waits, when the owner says no with the reason "Too expensive", then the repair shows "Refused" and the reason to the staff.
- REQ-7.b: Given a repair that waits, when the owner says no with an empty reason or only spaces, then the answer isn't saved, the page asks for a reason, and the repair still waits.
- REQ-7.c: Given a refused repair, when staff try to schedule a vendor, then no date is saved, and the page says that the owner refused.
- REQ-7.d: Given a repair refused at US$900, when staff save a new estimate of US$700, then the owner is asked again.

### REQ-8: The resident sees the reason
The resident sees the reason that the owner gave for a no.
- Source: 00-answers.md, "The resident sees that reason."
- Suggested: the resident sees the reason word for word, but not the amounts or the manager's part
- Suggested: this also counts when the owner refuses a higher final cost
- Screen: yes
- REQ-8.a: Given a refused repair, when its resident opens it, then they see that the owner refused, and the owner's reason.
- REQ-8.b: Given a refused repair, when a resident of another home tries to open it, then they see neither the repair nor the reason.
- REQ-8.c: Given a repair that the owner hasn't answered, when its resident opens it, then no reason is shown.
- REQ-8.d: Given a refused repair in an empty home, when the owner's reason is saved, then staff see it, and no resident is shown it.

### REQ-9: Remind the manager after 48 hours
If the owner hasn't answered after 48 hours, the manager gets a reminder. The repair still waits.
- Source: 00-answers.md, "If the owner hasn't answered after 48 hours, the manager gets a reminder. The repair still waits."
- Suggested: the 48 hours start when the owner is asked, and weekends count
- Suggested: there is one reminder for each request, sent to every property manager of the company, also for repairs below the manager's amount
- Screen: yes
- REQ-9.a: Given a repair of US$900 whose owner was asked 48 hours ago, when there is still no answer, then every property manager of the company gets one reminder that names the repair, and the repair still waits.
- REQ-9.b: Given an owner who answered after 47 hours, when 48 hours have passed, then no reminder is sent.
- REQ-9.c: Given a reminder that was sent, when another 48 hours pass without an answer, then no second reminder is sent, and staff still can't schedule a vendor.
- REQ-9.d: Given a repair that was closed while it waited, when 48 hours have passed, then no reminder is sent.

### REQ-10: Emergencies go ahead at once
An emergency, such as a water leak, a gas smell or no heating, goes ahead without waiting for the owner or a manager.
- Source: 00-answers.md, "Emergencies, such as a water leak, a gas smell or no heating, go ahead at once."
- Suggested: staff who can schedule repairs decide what is an emergency, and mark it on the repair
- Suggested: if staff take the mark away before the work starts, the normal rule counts again
- Screen: yes
- REQ-10.a: Given a gas smell with an estimate of US$3,000, when staff mark it as an emergency, then they can schedule a vendor at once, without the owner or a manager.
- REQ-10.b: Given a repair that waits for approval, when staff mark it as an emergency, then it stops waiting, and the owner can no longer answer the request.
- REQ-10.c: Given a resident, a vendor or an owner, when they try to mark a repair as an emergency, then it is refused.
- REQ-10.d: Given an emergency of US$3,000 that was marked by mistake, when staff take the mark away before the work starts, then the repair needs the owner's approval and a manager's look, and has no date.

### REQ-11: Tell the owner about an emergency
The owner is told right away when a repair goes ahead as an emergency.
- Source: 00-answers.md, "The owner is told right away."
- Suggested: this counts for every emergency, whatever it costs, within 1 minute after staff mark it, and in the same way as in REQ-3
- Screen: yes
- REQ-11.a: Given a water leak, when staff mark it as an emergency, then the owner has a message in the app within 1 minute that says which repair goes ahead without approval.
- REQ-11.b: Given an emergency without an estimate, when staff mark it, then the owner is still told, and the message says that there is no estimate yet.
- REQ-11.c: Given a repair already marked as an emergency, when staff save it again, then the owner gets no second message.

### REQ-12: Approve a higher final cost again
If the final cost is more than 10% above the approved estimate, the owner has to approve it again.
- Source: 00-answers.md, "If the final cost is more than 10% above the approved estimate, the owner has to approve it again."
- Suggested: staff enter the final cost on the repair when they know it, before or after it is closed
- Suggested: the owner answers as in REQ-4, REQ-7 and REQ-9; closing the repair doesn't wait for this
- Suggested: after a no, the final cost stays marked "Refused", and the company and the owner settle it outside the app
- Suggested: this counts only for repairs that the owner approved, so not for emergencies or for estimates below the owner's amount
- Screen: yes
- REQ-12.a: Given an approved estimate of US$1,000, when staff enter a final cost of US$1,101, then the owner is asked again, and sees both amounts.
- REQ-12.b: Given an approved estimate of US$1,000, when staff enter a final cost of US$1,100, then the owner isn't asked again.
- REQ-12.c: Given a final cost of US$1,500 that waits for approval, when staff correct it to US$1,050, then it no longer waits.
- REQ-12.d: Given a final cost that waits for approval, when the owner says no with a reason, then staff see "Refused" and the reason next to the final cost.
- REQ-12.e: Given an approved repair, when staff enter a negative amount or text as the final cost, then nothing is saved, and the page says why.

### REQ-13: Repairs that are already open
On the first day, open repairs with a vendor assigned continue without approval. All other open repairs follow the new rule.
- Source: 00-answers.md, "Repairs with a vendor assigned continue without approval. All others follow the new rule."
- Source: 00-answers.md, "Take your suggestion."
- Suggested: for the other open repairs with an estimate above the owner's amount, the owner is asked on the first day, and the 48 hours start then
- Screen: yes
- REQ-13.a: Given an open repair of US$900 with a vendor assigned before the first day, when staff schedule the vendor, then it works without approval.
- REQ-13.b: Given an open repair of US$900 without a vendor, when the first day starts, then the owner is asked, and no vendor can be scheduled until the owner says yes.
- REQ-13.c: Given a repair that was closed before the first day, when the first day starts, then nothing changes, and nobody gets a message about it.

## Must stay the same
- Staff add estimates, assign vendors and schedule jobs as today when a repair needs no approval.
- Residents and staff report repairs with photos, and staff or the resident close them.
- Owners see only their own properties, residents only their own repairs, and vendors only their own firm's jobs.
- Every company sees only its own data.
- Each role's permissions for repairs stay as the company administrator set them.
- Other notifications keep following each person's preferences.
- The audit log keeps recording who changed what, including the changes made here.
- Rent, invoices, card payments and owner statements don't change.

## Out of scope
- Paying for repairs in the app, or changing how a repair's cost reaches the owner.
- Automatic approval when the owner doesn't answer.
- Answering on the owner's behalf, or answering by email or SMS.
- Approval for repairs without an estimate: they can be scheduled as today. The rule starts when an estimate above the amount is saved.
- Different amounts for each owner or property.

## Later
- Block scheduling until a repair has an estimate.
- Ask the owner when the final cost goes above their amount although the estimate was below it.
- A written reason for each emergency.
- A reminder to the owner, too, when they don't answer.
- A message to the staff member who entered the estimate after each answer.
- The manager who looks must be someone other than the person who entered the estimate.
- Show the resident "Waiting for approval" while the repair waits.
- Tell the owner, before they send a no, that the resident will see the reason.
