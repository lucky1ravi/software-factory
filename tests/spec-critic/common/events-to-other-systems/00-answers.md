## 2026-12-22T19:21:40+00:00, client

1. Which events can a company send? (suggested: Five: new lead, new application, lease signed, rent payment received, rent payment failed. The company picks which ones go to each address, and none is picked at the start.)
2. What may a message contain about residents and applicants? (suggested: Only the event, its time, the property and unit, the amount for payments, and a link that needs a PropertyOS sign-in. No names, contact details, documents, or card or bank data.)
3. Who sets up, changes and removes addresses, and who can see them? (suggested: Only the company administrator, for their own company. Nobody else sees them, including the platform administrator. Every change goes in the audit log.)
4. How do we protect a company that enters a wrong or unsafe address? (suggested: Only secure addresses, starting with https, on the public internet are accepted. A new or changed address first gets a test message without real data, and stays off until that test succeeds.)
5. Must messages be readable in Slack directly, or may a company need Zapier in between? (suggested: Directly. The administrator chooses "Slack" or "Other" for each address. Zapier and CRMs use "Other", with one fixed format for everyone.)
6. How can the receiver know that a message really comes from PropertyOS? (suggested: Each "Other" address gets its own secret key, shown once, and every message carries a proof made with it. If the key is lost or leaked, the administrator replaces it, and the old one stops at once. Slack addresses don't get a key.)
7. What happens when an address doesn't answer or refuses a message? (suggested: Try again for 24 hours, with growing pauses, then mark the message as failed. After 3 days in which every attempt failed, switch the address off, and tell all company administrators in the app and by email. Missed messages aren't sent later.)
8. What does the administrator need to see afterwards? (suggested: For each address, the messages of the last 30 days, with event, time, result and reason for failure. They can only look, not send again.)
9. Which plans get this, and how many addresses? (suggested: Growth and Enterprise, at no extra price, with at most 5 addresses per company.)
10. When does sending start and stop? (suggested: Only events after the address is switched on are sent, within 1 minute, and nothing from before. The administrator can switch an address off or remove it at any time. Sending also stops when the company is suspended or its plan no longer includes this. Afterwards, addresses stay saved but off until the administrator switches them on.)

Answer: 1: There are five events: an application arrives, a lease is sent, a lease is signed, a payment is received, and a repair is created.
2: A list shows every event that was sent, with its result, the receiver's answer code, the number of tries and the exact content. The administrator can send a failed one again by hand.
3: Only a company administrator manages the addresses. For each address they give a name and choose the events. They can switch an address off and on again.
4: An address must start with https. Addresses inside a private or internal network are refused.
5: Take your suggestion.
6: Every message is signed with a secret, so that the receiver can check that it really comes from us. The administrator can replace the secret at any time, and the old one stops working at once.
7: If the receiver doesn't answer, we try again after 1 minute, 5 minutes, 30 minutes, 2 hours and 6 hours. That makes six tries in all. After 20 failed deliveries in a row, the address is switched off, and the page shows the reason.
8: A list shows every event that was sent, with its result, the receiver's answer code, the number of tries and the exact content. The administrator can send a failed one again by hand.
9: It's only for companies on the Growth and Enterprise plans.
10: They can switch an address off and on again. After 20 failed deliveries in a row, the address is switched off, and the page shows the reason.
