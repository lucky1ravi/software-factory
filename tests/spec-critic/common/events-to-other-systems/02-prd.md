# Send events to other systems

## Goal
Companies that use PropertyOS get their important events in their own tools, such as Slack, Zapier or their CRM, because they keep asking for it. It must stay safe even when a company sets it up wrongly.

## Users
- Company administrator: manages the addresses of their own company, follows what was sent, and sends failed events again.
- Receiver: the company's own tool, such as Slack, Zapier or a CRM. It gets the messages and can check that they come from PropertyOS.
- Everyone else (other staff, owners, residents, vendors, visitors, the platform administrator): has no access to this.

## Requirements

### REQ-1: Add an address
A company administrator can add an address that PropertyOS sends events to, and gives it a name.
- Source: 00-request.md, "PropertyOS should send it to an address they give us"
- Source: 00-answers.md, "For each address they give a name"
- Suggested: there is no maximum number of addresses per company, and a new address is switched on as soon as it is saved
- Screen: yes
- REQ-1.a: Given a company administrator who filled in a name, a valid address and one event, when they save, then the address is on the page with its name and is switched on.
- REQ-1.b: Given an empty name, when the administrator saves, then nothing is saved, and the page says that a name is needed.
- REQ-1.c: Given a company without addresses, when the administrator opens the page, then it says that there are no addresses yet.
- REQ-1.d: Given a lost connection, when the administrator saves, then the page says that the address wasn't saved, and what they typed is still there.

### REQ-2: Choose the events for an address
A company administrator chooses which of the five events go to each address.
- Source: 00-answers.md, "For each address they give a name and choose the events"
- Suggested: at least one event must be chosen
- Screen: yes
- REQ-2.a: Given an address with only "a payment is received" chosen, when a payment is received and a repair is created, then the address gets the payment event and not the repair event.
- REQ-2.b: Given two addresses that both have "a repair is created" chosen, when a repair is created, then each address gets the event once.
- REQ-2.c: Given no event chosen, when the administrator saves, then nothing is saved, and the page says that at least one event is needed.

### REQ-3: Choose "Slack" or "Other"
A company administrator chooses for each address whether it is "Slack" or "Other". Zapier and CRMs use "Other".
- Source: 00-answers.md, "The administrator chooses"
- Source: 00-answers.md, "Take your suggestion"
- Suggested: the choice can't be changed after the address is saved; the administrator adds a new address instead
- Screen: yes
- REQ-3.a: Given a new address, when the administrator chooses "Slack" and saves, then the page shows the address as "Slack".
- REQ-3.b: Given a new address with neither chosen, when the administrator saves, then nothing is saved, and the page asks for the choice.

### REQ-4: Change an address
A company administrator can change the name, the address and the chosen events of an address that exists.
- Source: 00-answers.md, "Only a company administrator manages the addresses"
- Suggested: chosen events apply to events after the change, and tries that are still waiting go to the changed address
- Screen: yes
- REQ-4.a: Given an address with a typing mistake, when the administrator corrects and saves it, then the next event goes to the corrected address only.
- REQ-4.b: Given an address that works, when the administrator changes it to one that starts with http, then the change is refused, the page says why, and the old address stays in use.
- REQ-4.c: Given a message that waits for its next try, when the administrator changes the address, then the next try goes to the changed address.

### REQ-5: Only company administrators have access
Only a company administrator can see or manage the addresses and the list of sent events, and only for their own company.
- Source: 00-answers.md, "Only a company administrator manages the addresses"
- Suggested: nobody else can look either, and a company administrator can't give this permission to another role
- Screen: yes
- REQ-5.a: Given a company administrator, when they open the page, then they see all addresses of their own company and none of another company.
- REQ-5.b: Given a property manager, broker, leasing agent or accountant, when they open the link to the page, then access is refused, and no address or message is shown.
- REQ-5.c: Given a platform administrator, when they open the link to a company's page, then access is refused, and no address or message is shown.
- REQ-5.d: Given an administrator of company A, when they try to open or change an address of company B, then it is refused, and nothing changes at company B.

### REQ-6: Only on Growth and Enterprise
Only companies on the Growth and Enterprise plans can use this.
- Source: 00-answers.md, "It's only for companies on the Growth and Enterprise plans"
- Suggested: when a company moves to Starter or is suspended, sending stops at once, waiting tries end as failed, and addresses stay saved; when it comes back, addresses that were on get new events again
- Screen: yes
- REQ-6.a: Given a company on Growth or on Enterprise, when its administrator opens the page, then they can add an address.
- REQ-6.b: Given a company on Starter, when its administrator opens the link to the page, then they can't add an address, and the page says that it needs the Growth or Enterprise plan.
- REQ-6.c: Given a company with an address that is on, when the company moves from Growth to Starter and a payment is received, then nothing is sent.
- REQ-6.d: Given that company moves back to Growth, when the next payment is received, then it is sent, and events from the time on Starter aren't.

### REQ-7: Only https addresses
An address must start with https.
- Source: 00-answers.md, "An address must start with https"
- Screen: yes
- REQ-7.a: Given an address on the public internet that starts with https, when the administrator saves it, then it is accepted.
- REQ-7.b: Given an address that starts with http, when the administrator saves it, then it is refused, and the page says that it must start with https.
- REQ-7.c: Given a text that isn't a web address, when the administrator saves it, then it is refused, and the page says why.

### REQ-8: No private or internal networks
Addresses inside a private or internal network are refused.
- Source: 00-answers.md, "Addresses inside a private or internal network are refused"
- Suggested: this is checked at saving and again before each try, because an address can later lead somewhere else; a try that is refused counts as a failed try
- Screen: yes
- REQ-8.a: Given an https address that leads to a private or internal network, when the administrator saves it, then it is refused, and the page says why.
- REQ-8.b: Given an https address with a public name that leads to a private or internal network, when the administrator saves it, then it is refused in the same way.
- REQ-8.c: Given a saved address that now leads to an internal network, when an event happens, then nothing is sent there, and the list shows the try as failed with this reason.
- REQ-8.d: Given a receiver that forwards the message to another address, when PropertyOS sends an event, then it doesn't follow, and the try counts as failed.

### REQ-9: Send the five events
PropertyOS sends a message when one of these five events happens: an application arrives, a lease is sent, a lease is signed, a payment is received, or a repair is created.
- Source: 00-answers.md, "an application arrives, a lease is sent, a lease is signed, a payment is received, and a repair is created"
- Source: 00-request.md, "When something important happens, such as a new application or a payment"
- Suggested: the first try is within 1 minute; a lease counts as signed when the last person has signed; a payment is any payment from a resident to the company, not the company's own PropertyOS invoice
- Screen: no
- REQ-9.a: Given an address with all five events chosen, when an application arrives, then the address gets one message about it within 1 minute.
- REQ-9.b: Given the same address, when a lease is sent for signature, then it gets one "lease sent" message within 1 minute.
- REQ-9.c: Given a lease that two people must sign, when the first signs, then nothing is sent, and when the second signs, then one "lease signed" message is sent within 1 minute.
- REQ-9.d: Given the same address, when a resident's payment is received by card or autopay, then it gets one "payment received" message within 1 minute.
- REQ-9.e: Given the same address, when a resident or a staff member creates a repair, then it gets one "repair created" message within 1 minute.
- REQ-9.f: Given a card payment that fails, when the failure is known, then no message is sent.
- REQ-9.g: Given addresses at companies A and B, when an event happens at company A, then company B's address gets nothing.

### REQ-10: Keep personal data out of messages
A message is safe to receive even if the company gave the wrong address, because it tells what happened but not to whom.
- Source: 00-request.md, "It has to be safe, because some of them will get this wrong"
- Suggested: a message holds only the event, its time, the property, the unit, and for payments the amount; never names, contact details, documents, repair descriptions, photos, or card or bank data
- Screen: no
- REQ-10.a: Given a payment by a resident, when the message is sent, then it holds the event, time, property, unit and amount, and nothing else about the resident or their card.
- REQ-10.b: Given an application with a name, phone number and documents, when the message is sent, then none of these are in it.
- REQ-10.c: Given a repair whose description contains a phone number, when the message is sent, then the description isn't in it.

### REQ-11: Readable in Slack
A message to a "Slack" address can be read in Slack directly, without Zapier in between.
- Source: 00-answers.md, "Must messages be readable in Slack directly"
- Source: 00-answers.md, "Take your suggestion"
- Screen: no
- REQ-11.a: Given a working "Slack" address, when a payment is received, then a sentence with the event, time, property, unit and amount appears in the Slack channel.
- REQ-11.b: Given a property name with special characters such as "&", "<" or "*", when the message appears in Slack, then the name reads exactly as in PropertyOS.
- REQ-11.c: Given a "Slack" address whose channel was deleted, when an event is sent, then the try counts as failed, and the list shows Slack's answer code.

### REQ-12: One fixed format for "Other"
Every message to an "Other" address has the same fixed format for all companies.
- Source: 00-answers.md, "with one fixed format for everyone"
- Source: 00-answers.md, "Take your suggestion"
- Screen: no
- REQ-12.a: Given "Other" addresses at two companies, when the same kind of event happens at both, then both messages have the same fields in the same form.
- REQ-12.b: Given a property without separate units, when an event is sent, then the unit field is there but empty, and the format stays the same.

### REQ-13: Sign every message
Every message is signed with a secret, so that the receiver can check that it comes from PropertyOS.
- Source: 00-answers.md, "Every message is signed with a secret, so that the receiver can check that it really comes from us"
- Suggested: each address has its own secret, which the page shows only once, right after the address is added
- Screen: yes
- REQ-13.a: Given a receiver with the right secret, when a message arrives, then the check of the signature succeeds.
- REQ-13.b: Given a message that was changed on its way, when the receiver checks it, then the check fails.
- REQ-13.c: Given a secret that was already shown, when the administrator opens the page again, then the secret isn't shown.
- REQ-13.d: Given two addresses, when a message for the first is checked with the secret of the second, then the check fails.
- REQ-13.e: Given a "Slack" address, when a message is sent, then it is signed too.

### REQ-14: Replace the secret
A company administrator can replace the secret of an address at any time. The old one stops working at once.
- Source: 00-answers.md, "The administrator can replace the secret at any time, and the old one stops working at once"
- Suggested: the new secret is shown once, and tries that are still waiting are signed with the new one
- Screen: yes
- REQ-14.a: Given an address with a secret, when the administrator replaces it, then the new secret is shown once, and the next message is signed with it.
- REQ-14.b: Given a replaced secret, when the receiver checks the next message with the old one, then the check fails.
- REQ-14.c: Given a message that waits for its next try, when the secret is replaced, then that try is signed with the new secret.
- REQ-14.d: Given a lost connection, when the administrator tries to replace the secret and the request doesn't arrive, then the old secret keeps working, and the page says that it wasn't replaced.

### REQ-15: Try again
If the receiver doesn't answer, PropertyOS tries again after 1 minute, 5 minutes, 30 minutes, 2 hours and 6 hours. That makes six tries in all.
- Source: 00-answers.md, "we try again after 1 minute, 5 minutes, 30 minutes, 2 hours and 6 hours. That makes six tries in all"
- Suggested: each pause counts from the previous try; no answer within 10 seconds, or an answer code outside 200 to 299, is a failed try; after the sixth failed try the delivery is failed
- Screen: no
- REQ-15.a: Given a receiver that doesn't answer the first try, when 1 minute has passed, then a second try with the same content is made.
- REQ-15.b: Given a receiver that answers the third try with code 200, when that answer arrives, then the delivery succeeded, and no more tries follow.
- REQ-15.c: Given a receiver that never answers, when the sixth try has failed, then the delivery is failed, and no seventh try follows by itself.
- REQ-15.d: Given a receiver that answers with code 500, when the answer arrives, then the try counts as failed, and the next one follows after its pause.
- REQ-15.e: Given two addresses of which one doesn't answer, when an event happens, then the other still gets its message within 1 minute.

### REQ-16: Switch an address off
A company administrator can switch an address off.
- Source: 00-answers.md, "They can switch an address off and on again"
- Suggested: tries that are still waiting end as failed at once
- Screen: yes
- REQ-16.a: Given an address that is on, when the administrator switches it off, then the page shows it as off, and the next event isn't sent there.
- REQ-16.b: Given a message that waits for its next try, when the address is switched off, then no more tries follow, and the list shows the delivery as failed because the address was switched off.
- REQ-16.c: Given a second administrator who already switched the address off, when the first one does the same, then it stays off, and no error appears.

### REQ-17: Switch an address on again
A company administrator can switch an address on again, whether a person or PropertyOS switched it off.
- Source: 00-answers.md, "They can switch an address off and on again"
- Suggested: events that happened while it was off aren't sent later, and the count of failed deliveries in a row starts again at 0
- Screen: yes
- REQ-17.a: Given an address that is off, when the administrator switches it on, then the page shows it as on, and the next chosen event is sent there.
- REQ-17.b: Given 3 payments that were received while the address was off, when it is switched on, then none of these 3 is sent.
- REQ-17.c: Given an address that PropertyOS switched off after 20 failed deliveries, when it is switched on and the next delivery fails, then it stays on.

### REQ-18: Switch off after 20 failed deliveries
After 20 failed deliveries in a row, PropertyOS switches the address off, and the page shows the reason.
- Source: 00-answers.md, "After 20 failed deliveries in a row, the address is switched off, and the page shows the reason"
- Suggested: a delivery is one event with all its six tries, not a single try; events sent again by hand don't change the count
- Screen: yes
- REQ-18.a: Given 19 failed deliveries in a row, when the next delivery fails too, then the address is switched off, and the page says that 20 deliveries in a row failed.
- REQ-18.b: Given 19 failed deliveries in a row, when the next delivery succeeds, then the address stays on, and the count starts again at 0.
- REQ-18.c: Given one event whose six tries all failed, when they are counted, then this is 1 failed delivery.
- REQ-18.d: Given two addresses of one company, when one is switched off after 20 failed deliveries, then the other stays on.

### REQ-19: See what was sent
A list shows every event that was sent, with its result, the receiver's answer code, the number of tries and the exact content.
- Source: 00-answers.md, "A list shows every event that was sent, with its result, the receiver's answer code, the number of tries and the exact content"
- Suggested: each line also shows the time and the address's name; the result is "Waiting", "Delivered" or "Failed"; lines have no end date
- Screen: yes
- REQ-19.a: Given a delivery that succeeded on the second try, when the administrator opens the list, then it shows "Delivered", the answer code, 2 tries and the exact content that was sent.
- REQ-19.b: Given a receiver that never answered, when the administrator opens the list, then it shows "Failed", 6 tries, and "no answer" instead of a code.
- REQ-19.c: Given an event that went to two addresses, when the administrator opens the list, then there is one line for each address, each with its own result.
- REQ-19.d: Given a company that hasn't sent anything, when the administrator opens the list, then it says that nothing was sent yet.
- REQ-19.e: Given any line in the list, when the administrator looks at the content, then the secret isn't in it.

### REQ-20: Send a failed event again
A company administrator can send a failed event again by hand.
- Source: 00-answers.md, "The administrator can send a failed one again by hand"
- Suggested: this makes one try with the same content, adds 1 to the number of tries, and works only while the address is on
- Screen: yes
- REQ-20.a: Given a failed event with 6 tries and a receiver that works again, when the administrator sends it again, then the list shows "Delivered" and 7 tries.
- REQ-20.b: Given a receiver that still doesn't answer, when the administrator sends the event again, then it stays "Failed" with 7 tries, and no more tries follow by themselves.
- REQ-20.c: Given a failed event, when the administrator presses the button twice in a row, then it is sent only once.
- REQ-20.d: Given a delivered or waiting event, when the administrator looks at it, then it can't be sent again.
- REQ-20.e: Given an address that is off, when the administrator looks at its failed event, then it can't be sent, and the page says that the address must be switched on first.

## Must stay the same
- Applications, leases, payments and repairs work as before, and don't wait for a receiver, even if it is slow or doesn't answer.
- Notifications in the app, by email and by SMS still go out, by each person's preferences.
- Every company's data stays separate, and the platform administrator still never sees a company's leases or payments.
- The audit log still records who changed what. That covers changes to addresses too, but never shows a secret.
- The plans' other features, and the monthly invoice for the PropertyOS account, don't change.

## Out of scope
- Other events, such as a new lead or a failed payment.
- Use on the Starter plan.
- Events from before an address was added.
- Receiving anything from other systems: PropertyOS only sends.
- An own format for each company or for each tool.

## Later
- Remove an address completely. For now, it can be switched off.
- A test message without real data before an address is switched on.
- Tell the company administrators in the app and by email when an address is switched off.
- A link in each message that opens the item in PropertyOS after sign-in.
- A number in each message by which the receiver can recognise one that arrives twice.
- A maximum number of addresses per company.
- Delete old lines from the list after a fixed time, such as 30 days.
