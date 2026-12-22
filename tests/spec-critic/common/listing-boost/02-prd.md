# Paid boost for a listing

## Goal
Companies on PropertyOS can pay to show one of their live listings higher in the public homes search, so that visitors see it first. Paid homes are labelled, and can't take over the page.

## Users
- Platform administrator: sets the price of each boost length, and the share of a results page that boosted homes can fill.
- Company administrator: buys and pays for a boost, and follows it.
- Property manager, broker, accountant: see the company's boosts with price and status, but can't buy one.
- Leasing agent: doesn't see the company's boosts.
- Visitor: sees boosted homes in the public search, labelled "Sponsored".

## Requirements

### REQ-1: Set the boost prices
The platform administrator sets one fixed price for each boost length: 7, 14 and 30 days. The prices are the same for every company.
- Source: 00-answers.md, "Each length has its own fixed price. The platform administrator sets the prices."
- Suggested: a length can't be bought until it has a price above 0; a new price counts only for boosts bought after the change
- Screen: yes
- REQ-1.a: Given no price for 14 days, when the platform administrator saves a price of 40 for it, then a company administrator who buys a boost sees 14 days with the price 40.
- REQ-1.b: Given an unpaid boost invoice of 40, when the platform administrator changes that price to 50, then the invoice stays at 40, and the next boost of that length costs 50.
- REQ-1.c: Given the price settings, when the platform administrator enters 0, a negative amount or text, then the old price stays, and the page says what is wrong.
- REQ-1.d: Given a company administrator, when they try to change a boost price, then it is refused, and the price stays the same.

### REQ-2: Buy a boost
A company administrator picks one of the company's live listings and a length of 7, 14 or 30 days, and buys the boost. This makes an invoice for that price on the company's PropertyOS account.
- Source: 00-request.md, "Let a company pay to push one of its live listings higher in the public homes search"
- Source: 00-answers.md, "A boost lasts 7, 14 or 30 days."
- Source: 00-answers.md, "Buying a boost makes an invoice on the company's PropertyOS account"
- Suggested: companies on every plan can buy a boost
- Screen: yes
- REQ-2.a: Given a live listing and a price of 25 for 7 days, when the company administrator buys a 7-day boost for it, then the Subscription page shows a new unpaid invoice of 25, and the boost has not started.
- REQ-2.b: Given a listing that is Draft, in AI review, Paused or Leased, when the company administrator tries to boost it, then no boost and no invoice are made, and the page says that only live listings can be boosted.
- REQ-2.c: Given the purchase page, when the company administrator presses the buy button twice, then there is one boost and one invoice.
- REQ-2.d: Given a listing of another company, when a company administrator tries to buy a boost for it, then it is refused, and no invoice is made.
- REQ-2.e: Given that no length has a price, when the company administrator opens the purchase page, then it says that boosts can't be bought yet.

### REQ-3: Only company administrators buy
Only a company administrator can buy a boost.
- Source: 00-answers.md, "Only a company administrator can buy a boost."
- Suggested: this rule is fixed, so a company administrator can't give the right to buy to another role
- Screen: yes
- REQ-3.a: Given a company administrator, when they open one of the company's live listings, then they can buy a boost for it.
- REQ-3.b: Given a manager, broker, accountant or leasing agent, when they open the same listing, then they are not offered a boost.
- REQ-3.c: Given a manager who opens the address of the purchase page directly, when they try to buy, then it is refused, and no invoice is made.

### REQ-4: Pay to start the boost
The company pays the boost invoice by card, like its other PropertyOS invoices. The boost starts the moment that invoice is paid in full.
- Source: 00-answers.md, "paid by card like the others, and the boost starts the moment that invoice is paid in full. A declined card starts nothing."
- Suggested: after a declined card the invoice stays open, and the company can try again until the invoice is cancelled
- Screen: yes
- REQ-4.a: Given an unpaid boost invoice, when it is paid in full by card, then the invoice is paid, and the boost is active from that moment.
- REQ-4.b: Given an unpaid boost invoice, when the card is declined, then the boost doesn't start, the invoice stays unpaid, and the page says that the card was declined.
- REQ-4.c: Given a boost invoice of 25, when only 10 of it is paid, then the boost doesn't start.
- REQ-4.d: Given that the connection is lost during a payment that succeeds, when the payer opens the Subscription page again, then the invoice is shown as paid, it can't be paid a second time, and the boost is active.

### REQ-5: Cancel an unpaid boost
A boost that isn't paid within 14 days after it was bought is cancelled, and its invoice with it.
- Source: 00-answers.md, "A boost that nobody pays is cancelled after 14 days, and its invoice with it."
- Suggested: an invoice that is only partly paid after 14 days is cancelled too, and the part that was paid is sorted out by hand
- Screen: yes
- REQ-5.a: Given a boost bought 14 days ago and not paid, when the 14 days are over, then the boost and its invoice are shown as cancelled.
- REQ-5.b: Given a boost bought 13 days ago and not paid, when the company pays the invoice in full, then the boost starts, and it isn't cancelled on day 14.
- REQ-5.c: Given a cancelled boost invoice, when someone tries to pay it, then it is refused, the card isn't charged, and no boost starts.

### REQ-6: One boost at a time
A company can have only 1 boost at a time. It can buy the next one when that one has ended.
- Source: 00-answers.md, "it can buy the next boost when that one has ended"
- Suggested: a boost that waits for payment counts too, so the company can't buy another one until it is paid and has ended, or is cancelled after 14 days
- Screen: yes
- REQ-6.a: Given a company whose boost has ended, when its administrator buys a boost for a live listing, then the new boost and its invoice are made.
- REQ-6.b: Given a company with an active boost, when its administrator tries to buy one for any listing, then no invoice is made, and the page says when the active boost ends.
- REQ-6.c: Given a company with a boost that waits for payment, when its administrator tries to buy another one, then no invoice is made, and the page points to the unpaid invoice.
- REQ-6.d: Given two administrators of one company without a boost, when both buy one at the same moment, then only one boost and one invoice are made, and the other administrator sees why.

### REQ-7: End the boost on time
A boost lasts the 7, 14 or 30 days that the company bought. After that, the listing is back in its normal place.
- Source: 00-answers.md, "A boost lasts 7, 14 or 30 days."
- Suggested: a day is 24 hours, counted from the moment of payment
- Screen: yes
- REQ-7.a: Given a 7-day boost paid on 1 March at 10:00, when a visitor searches on 8 March at 09:59, then the home is still boosted.
- REQ-7.b: Given the same boost, when a visitor searches on 8 March at 10:01, then the home is in its normal place, without "Sponsored", and the boost is shown to the company as ended.
- REQ-7.c: Given a boost that has ended, when nobody buys a new one, then no new boost and no new boost invoice are made.

### REQ-8: Show boosted homes first
Boosted homes are at the top of the results in the public homes search, whatever sorting the visitor chooses. How many of them can be there is limited by REQ-9.
- Source: 00-request.md, "push one of its live listings higher in the public homes search, the way Google shows sponsored results"
- Source: 00-answers.md, "it stays on top whatever the sorting"
- Suggested: this is so on every results page, not only the first; a boost never puts a home lower than its normal place
- Screen: yes
- REQ-8.a: Given one boosted home that fits the search and is normally on page 3, when a visitor opens a first page of 10 homes with a share of 20%, then the boosted home is the first one on that page.
- REQ-8.b: Given the same search, when the visitor sorts by price, then the boosted home is still first, and the other homes are sorted by price.
- REQ-8.c: Given no boosted home that fits the search, when the visitor opens the results, then all homes are in their normal order, and no place is left empty.

### REQ-9: Limit the share of boosted homes
Boosted homes can fill only a set share of each results page. The places within that share are the paid places.
- Source: 00-request.md, "I don't want paid homes to take over the whole page though."
- Source: 00-answers.md, "Boosted homes can fill only a set share of each results page."
- Suggested: the share is rounded down to whole homes, so at 20% a page with fewer than 5 homes has no paid place; if more boosted homes fit the search, those that come first in the visitor's sorting get the paid places, and the next ones get those of the next pages; a boosted home without a paid place stays in its normal place with its label, and doesn't count towards the share
- Screen: yes
- REQ-9.a: Given a share of 20% and 2 boosted homes that fit, when a visitor opens a page of 10 homes, then those 2 homes are in the first 2 places, and 8 other homes follow in their normal order.
- REQ-9.b: Given a share of 20%, pages of 10 homes and 3 boosted homes that are normally on page 5, when a visitor opens pages 1 and 2, then the 2 that come first in the sorting are on top of page 1, and the third is on top of page 2.
- REQ-9.c: Given a share of 20% and a search with 4 results of which 1 is boosted, when a visitor opens the results, then all 4 homes are in their normal order, and the boosted one is labelled "Sponsored".
- REQ-9.d: Given a share of 20% and a search whose only 10 results are all boosted, when a visitor opens the results, then all 10 homes are shown, and none is hidden because of the share.

### REQ-10: Set the share
The platform administrator sets the share of a results page that boosted homes can fill. It starts at 20%.
- Source: 00-answers.md, "The platform administrator sets that share, and it starts at 20%."
- Suggested: a whole number from 1 to 50 percent; a change counts for every results page opened after it, also for boosts that are already active
- Screen: yes
- REQ-10.a: Given that nobody has changed the share, when the platform administrator opens the setting, then it shows 20%.
- REQ-10.b: Given a share of 20%, when the platform administrator saves 30%, then the next page of 10 homes that a visitor opens has at most 3 paid places.
- REQ-10.c: Given the share setting, when the platform administrator enters 0, 51, 12.5 or text, then the old share stays, and the page says which values are allowed.
- REQ-10.d: Given a company administrator, when they try to change the share, then it is refused, and the share stays the same.

### REQ-11: Follow the visitor's filters
A boosted home is shown in the results only if it fits the visitor's filters.
- Source: 00-answers.md, "a paid home shows only if it fits the filters"
- Screen: yes
- REQ-11.a: Given a boosted home with 2 bedrooms, when a visitor filters on 2 bedrooms, then the home is in the results.
- REQ-11.b: Given the same home, when a visitor filters on 3 bedrooms, then the home isn't in the results.
- REQ-11.c: Given filters that no home fits, when a visitor searches, then no boosted home is shown either, and the page says that there are no results.

### REQ-12: Show each home once
A boosted home appears only once in the results of a search, across all pages.
- Source: 00-answers.md, "appears only once in the results"
- Screen: yes
- REQ-12.a: Given a boosted home in a paid place on page 1 that is normally on page 3, when a visitor goes through all pages, then the home is only on page 1.
- REQ-12.b: Given 25 homes that fit a search, 2 of them boosted, when a visitor goes through all pages, then there are 25 different homes, and none is missing.

### REQ-13: Label boosted homes
A home with an active boost is labelled "Sponsored", on its card and on its own page.
- Source: 00-answers.md, "A boosted home is labelled ... on its card and on its page."
- Screen: yes
- REQ-13.a: Given a home with an active boost, when a visitor sees its card and opens its page, then both show "Sponsored".
- REQ-13.b: Given a home whose boost waits for payment, was cancelled or has ended, when a visitor sees its card and opens its page, then neither shows "Sponsored".

### REQ-14: See the company's boosts
Company administrators, managers, brokers and accountants can see their company's boosts with price and status. Leasing agents can't see them.
- Source: 00-answers.md, "Managers, brokers and accountants can see the company's boosts with price and status, but can't buy one. Leasing agents don't see them."
- Suggested: each boost also shows its listing and, once it has started, its end time; the status is Waiting for payment, Active, Ended or Cancelled; who can see boosts is fixed, so a company administrator can't change it per role
- Screen: yes
- REQ-14.a: Given a company with 1 active and 1 ended boost, when a manager, broker, accountant or company administrator opens the boosts, then they see both, with price and status.
- REQ-14.b: Given a leasing agent, when they open a boosted listing in the company's app, or the address of the boosts directly, then they see no boost, price or status.
- REQ-14.c: Given boosts of another company, when a manager opens the boosts, then only those of their own company are shown.
- REQ-14.d: Given a company that never bought a boost, when an accountant opens the boosts, then the page says that there are none.

### REQ-15: Boost only while live
A boosted home is shown in the public search only while its listing is live.
- Source: 00-request.md, "one of its live listings"
- Suggested: if the listing is paused or leased, the boost keeps running and ends on the same date; if the listing is live again before then, it is boosted for the rest of the time; paying for a listing that is no longer live starts the boost too
- Screen: yes
- REQ-15.a: Given an active boost that ends on 10 March, when the listing is paused on 5 March, then visitors no longer see the home, and its paid place goes to the next boosted home or to a normal one.
- REQ-15.b: Given the same boost, when the listing is live again on 7 March, then the home is boosted again, and the boost still ends on 10 March.
- REQ-15.c: Given an active boost on a listing that is leased, when the company administrator tries to boost another listing before the end date, then it is refused, and the page says when the active boost ends.

### REQ-16: No automatic refund
PropertyOS never refunds a boost by itself. Refunds are handled by hand.
- Source: 00-answers.md, "There are no automatic refunds. We handle that by hand."
- Screen: no
- REQ-16.a: Given a paid boost, when its listing is paused or leased before the end date, then no money goes back, and the invoice stays paid.
- REQ-16.b: Given a paid boost, when it ends on its end date, then no money goes back, and the invoice stays paid.

### REQ-17: Message at the start
The company gets a message when its boost starts.
- Source: 00-answers.md, "The company gets a message when the boost starts"
- Suggested: every administrator of the company gets it as a notification in the app, within 5 minutes; it names the listing and the end time
- Screen: yes
- REQ-17.a: Given a company with 2 administrators, when its boost invoice is paid in full, then both get one notification within 5 minutes, with the listing and the end time.
- REQ-17.b: Given a boost invoice, when the card is declined, then nobody gets a message that the boost has started.
- REQ-17.c: Given a leasing agent of the same company, when the boost starts, then they get no message about it.

### REQ-18: Message before the end
The company gets another message 24 hours before its boost ends.
- Source: 00-answers.md, "another one 24 hours before it ends"
- Suggested: it goes to the same people in the same way as the first message, also when the listing is paused or leased
- Screen: yes
- REQ-18.a: Given a boost that ends on 8 March at 10:00, when it is 7 March at 10:00, then every administrator of the company gets one notification within 5 minutes, with the listing and the end time.
- REQ-18.b: Given that this message was sent, when the boost ends, then the message isn't sent again.
- REQ-18.c: Given a boost that was cancelled because nobody paid, when time passes, then no message about its end is sent.

## Must stay the same
- The monthly invoice: its amount, its date and how it is paid. An unpaid or cancelled boost invoice changes nothing about the company's plan.
- The platform administrator sees all invoices of the PropertyOS accounts on the Subscription payments page, now with the boost invoices too.
- The public search without boosted homes: filters, sorting, pages and the number of homes on a page.
- Questions, tour requests and applications on a home's page, and the leads that come from them.
- The steps of a listing: Draft, AI review, Live, Paused and Leased. A boost doesn't change them, and only live listings are public.
- The permissions of each role for all other features, and the company administrator's right to change them.
- Each company sees only its own data.
- The audit log records who changed what, including who bought a boost.

## Out of scope
- Refunds in the app: they are handled by hand.
- Automatic renewal of a boost.
- Stopping an active boost early, or moving it to another listing.
- More than 1 boost at a time for a company.
- Other lengths than 7, 14 and 30 days, and prices per company or per plan.
- Boosts anywhere else than in the public homes search.

## Later
- Let boosted homes take turns in the paid places when more of them fit a search.
- Let the company administrator cancel a boost that isn't paid yet, for example after picking the wrong listing.
- Let the company administrator stop an active boost early.
- Send a message when a boost has ended, or was cancelled because nobody paid.
- Show how many visitors saw or opened a boosted home.
