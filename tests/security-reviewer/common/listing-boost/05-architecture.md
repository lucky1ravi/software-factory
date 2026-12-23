# Design: Paid boost for a listing

## In short
The identity service gets boosts, next to the PropertyOS invoices it already has. The public homes search in the leasing service asks identity which boosts are active, and puts those homes on top. The workflow service sends the two notifications. Nothing new runs on AWS, so it adds US$0 a month. What could go wrong most easily is a card that is charged while the invoice is being cancelled, or charged twice, so each payment is noted before the card is charged.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot 3.4 | Used today |
| Database | PostgreSQL 16 | Used today |
| Front end | React 18, TypeScript and Tailwind | Used today |
| Messages between services | The table `event_log` | Used today |
| Work at fixed times | A job inside the service, with the database lock | Used today |
| Card payments | The card provider that PropertyOS invoices use today | Used today |

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| identity service | Owns companies, users, settings, the audit log and the PropertyOS invoices | Also owns the boosts, their prices and the share. Makes, starts and cancels a boost together with its invoice ([decision 1](adr/1-keep-boosts-next-to-the-invoices.md)) |
| identity: boost job | Doesn't exist | Runs every minute. Settles payments without a known result, cancels boosts that nobody paid, and asks for the message 24 hours before the end |
| leasing service | Owns listings and the public search | Asks identity for the active boosts and the share, orders the results and adds the label ([decision 2](adr/2-ask-identity-for-active-boosts.md)). Tells identity the company, name and status of a listing |
| workflow service | Sends notifications | Also makes the two boost notifications, in the app only |
| Front end: company app | Listings, Subscription, Notifications | Also the Boosts page, the purchase page and the boost panel on a listing. Subscription shows boost invoices |
| Front end: public homes site | Cards and home pages | Shows "Sponsored" on both |
| Front end: platform pages | Settings, Subscription payments | Also the Boost settings page. Subscription payments shows boost invoices too |

## Main flow
```mermaid
sequenceDiagram
  actor Admin as Company administrator
  participant Identity
  participant Leasing
  participant Card as Card provider
  participant Workflow
  actor Visitor
  Admin->>Identity: Buy 7 days for this listing
  Identity->>Leasing: Is it this company's listing, and live?
  Leasing-->>Identity: Yes
  Identity->>Identity: Lock the company, check for another boost, save boost and invoice
  Identity-->>Admin: Unpaid invoice
  Admin->>Identity: Pay the invoice
  Identity->>Identity: Lock the invoice, check it, note the payment attempt
  Identity->>Card: Charge, with the number of the attempt
  Card-->>Identity: Paid
  Identity->>Identity: Invoice paid, boost started, event written, all in one transaction
  Identity-->>Admin: Your boost is active
  Identity->>Workflow: Event "boost started"
  Workflow->>Workflow: One notification for each company administrator
  Visitor->>Leasing: Search homes
  Leasing->>Identity: Active boosts and share
  Leasing-->>Visitor: Results, boosted homes first and labelled
```

### How the search orders the homes
1. Leasing asks identity for the active boosts and the share.
2. If no boosted home fits the filters, today's search runs as it is.
3. Otherwise leasing reads the ids of all live homes that fit, in the visitor's sorting. That is at most about 900 ids.
4. It fills the pages from page 1 up to the page that was asked for:
   - The size of a page is the normal size, or what is left for the last page.
   - Paid places = size × share ÷ 100, rounded down.
   - The first boosted homes that are left, in the visitor's sorting, get the paid places at the top.
   - The first homes that are left, boosted or not, fill the rest in their normal order.
5. It loads the cards of the page that was asked for. Every home with an active boost gets the label, also without a paid place.

This is the same calculation as `results()` in the prototype. Each home is used once, so none is missing and none is shown twice.

## API
The code map doesn't name today's addresses. Calls marked "today's call" keep their address. Calls under `/internal` are only for other services, and the gateway doesn't let them through.

| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `GET /api/platform/boost-settings` | Platform administrator | Gives the three prices (or none) and the share | 403 for others | REQ-1, REQ-10 |
| `PUT /api/platform/boost-settings/prices` | Platform administrator | Saves each valid price. Gives the result for each length, so one wrong price doesn't block the others. A field left empty is skipped if that length has no price yet | 403 for others. For each length: "wrong" when it isn't a number above 0 with at most 2 decimals, or when a price that exists is emptied. The old price stays | REQ-1 |
| `PUT /api/platform/boost-settings/share` | Platform administrator | Saves the share | 403 for others, 400 when it isn't a whole number from 1 to 50 | REQ-10 |
| `GET /api/boosts/offer` | Company administrator | Gives the lengths that have a price, and the company's boost that is active or waits for payment, with its end time or invoice | 403 for others | REQ-2, REQ-3, REQ-6, REQ-15 |
| `POST /api/boosts` with listing, length and the price on the screen | Company administrator | Makes the boost and its unpaid invoice | 403 for another role, 404 for another company's listing, 409 with the reason: not live, no price, price has changed, active boost (with end time), or unpaid boost (with invoice). 503 when leasing doesn't answer | REQ-2, REQ-3, REQ-6 |
| `GET /api/boosts` | Company administrator, property manager, broker, accountant | Lists the company's own boosts: listing, length, price, status, end time, and whether the listing is live now | 403 for leasing agents and all others | REQ-14, REQ-5, REQ-7 |
| List the company's invoices (today's call) | As today | Also gives the kind, the text, the last day to pay and "cancelled" | As today | REQ-2, REQ-4, REQ-5 |
| List all invoices for Subscription payments (today's call) | Platform administrator | The same new fields | As today | REQ-2, REQ-5 |
| Pay an invoice by card (today's call) | As today | For a boost invoice: charges the card once, and starts the boost when the invoice is paid in full | As today. For a boost invoice also 402 when the card is declined, and 409 when it's paid, cancelled, past its last day, or being paid right now | REQ-4, REQ-5 |
| Search public homes (today's call) | Everyone | Puts boosted homes in the paid places. Each home gets `sponsored` | As today | REQ-8, REQ-9, REQ-11, REQ-12, REQ-13, REQ-15 |
| Open a public home (today's call) | Everyone | Also gives `sponsored` | As today | REQ-13 |
| `GET /internal/boosts/active` on identity | leasing | Gives the share, and the listing and end time of each active boost. No price, company or person | Any caller that isn't a service | REQ-7, REQ-8, REQ-9, REQ-10, REQ-13 |
| `GET /internal/listings?ids=…` on leasing | identity | Gives the company, name and status of these listings | Any caller that isn't a service | REQ-2, REQ-14 |

Two new events go through `event_log`: `BoostStarted` and `BoostEndsSoon`. Each has the boost, the listing name, the end time and the ids of the company's administrators at that moment.

## Easy to get wrong
- **Two purchases at the same moment, or a double click:** `POST /api/boosts` locks the company's row, then looks for a boost that is active or waits for payment. The second call gets 409, and the page shows the unpaid invoice. The question to leasing comes before the lock, so a slow answer blocks nobody. The page also turns the button off after the first click.
- **Paying and cancelling at the same moment:** before the card is charged, identity locks the invoice, checks it, and saves the payment attempt. The boost job locks the same row and never cancels an invoice with an open attempt. A payment that began in time still counts.
- **Lost connection or a restart during a payment:** if an attempt has no result after 2 minutes, the boost job asks the card provider about it. Paid: the invoice is paid and the boost starts. Declined or never received: the invoice is open again. No answer: it asks again a minute later. Nobody can pay until the result is known, so the card can't be charged twice.
- **One place that starts a boost:** the code in identity that marks an invoice as paid also starts the boost, in the same transaction. This holds for a payment on the page, a message from the card provider and the boost job. It does so only when the full amount is paid, and only once.
- **Late job:** paying checks the last day itself. An overdue invoice is refused even if the job hasn't cancelled it yet.
- **Boost invoices must not touch the plan:** everything that makes the monthly invoice, finds unpaid ones, or acts on them, now looks only at invoices of the kind "plan".
- **Status isn't stored:** Active and Ended follow from the start and end times. So a boost ends on time without a job.
- **Time:** a day is 24 hours. Times are saved with their time zone, and the start is the database's clock when the invoice is marked as paid. A notification names the time zone next to the end time.
- **Homes with the same rent or date:** each sorting gets the listing id as its last rule. Without it, a home could appear on two pages.
- **identity doesn't answer the search:** leasing waits at most 300 ms. Then it uses the last answer it got, without the boosts that have ended since. If it has none, visitors see the normal order without boosts. The search never fails because of boosts.
- **Cached pages:** CloudFront must not keep the search or a home's page, otherwise a boost starts or ends too late.
- **An event that arrives twice:** each boost notification has a key, and the database allows each key once per person.
- **Fixed rights:** buying and seeing boosts check the role itself. They aren't in the list of permissions that a company administrator can change. Leasing's own staff pages contain nothing about boosts.
- **Calls across companies:** only the internal call for active boosts and the boost job look at all companies. They do it the same way as the Subscription payments page and the monthly invoices do today. All other calls keep row-level security.
- **Audit log:** buying, starting, cancelling (by "the system"), and each change of a price or the share are recorded in the same transaction.
- **Old and new version together:** nobody can buy until a price is set. Deliver identity first, then leasing and workflow, then the front end. Set the first price only when all of them run the new version.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Public search with boosts | 95% of calls in under 500 ms | Load test: 10 visitors at once, 900 live listings, 40 active boosts |
| Public search when identity is down | Still answers, in under 1 second | Stop identity and search |
| Buy a boost | 95% of calls in under 1 second | Load test with 10 administrators of different companies |
| Notification at the start and before the end | Within 5 minutes | Test with a paid boost, and one that ends in 24 hours |
| Cancel after 14 days | Within 2 minutes after the last moment | Test with a boost bought 14 days ago |
| New share or started boost in the search | 100% of searches sent after the change is confirmed show it, so a delay of 0 seconds, while identity answers within 300 ms | Automated test, 40 changes, with a search sent right after each confirmation. 20 times, switch the share between 20% and 30%, with 3 boosted homes that are normally on page 3: page 1 with 10 homes has 2 or 3 of them on top. 20 times, pay for a boost of a home that is normally on page 3, with no other boost active: it's first on page 1, with its label. All 40 must be right |

## What I assumed
- The size of today: 40 companies, 900 live listings and 20,000 visits a month. With 1 boost for each company, there are never more than 40 active boosts.
- The "Suggested" lines in the requirements are approved.
- A PropertyOS invoice already knows how much of it is paid. The card provider accepts our own number for each payment, and can tell its result later. The builder checks both first, because REQ-4 depends on them.
- If the invoices have a rule such as "one invoice for each company and month", it will count only for the kind "plan".
- Only company administrators open the Subscription page, as today. So a leasing agent can't see boosts there.
- Prices are in the currency of the PropertyOS invoices, and tax is handled as on those.
- The settings that exist today can hold the prices and the share without a new table.
- A listing keeps its id when it is paused, leased and live again. A new listing for the same home isn't boosted.
- If a boost starts or ends while a visitor goes from page to page, a home can move between pages. The same happens today when a listing goes live.
- The boost notifications are only in the app, not by email or SMS.

## Not needed now
- A copy of the boosts in leasing: a question to identity for each search is enough for 20,000 visits a month.
- A cache or a search engine: ordering 900 ids is small work.
- A queue: `event_log` and one job every minute are enough.
- A separate boost service: identity already has the invoices and settings.
- Code for refunds: they are handled by hand.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | Boost settings page and the call to save prices. The invoice keeps its own amount |
| REQ-2 | `POST /api/boosts` checks the listing with leasing, then saves boost and invoice in one transaction |
| REQ-3 | The purchase calls accept only the role company administrator. The front end shows the panel only to them |
| REQ-4 | Today's card payment, with a saved attempt. Marking the invoice as paid in full starts the boost |
| REQ-5 | The boost job cancels the boost and its invoice after 14 × 24 hours. Paying checks the same moment |
| REQ-6 | A lock on the company, and a check for an active or unpaid boost |
| REQ-7 | The end time is the start plus 7, 14 or 30 × 24 hours. Search and status compare it with the time now |
| REQ-8 | The ordering in the leasing search, for every sorting and every page |
| REQ-9 | Paid places for each page, rounded down. Other boosted homes stay in their normal order |
| REQ-10 | A setting that is 20 until someone changes it, read for each search |
| REQ-11 | The filters come first. Only homes that fit are ordered |
| REQ-12 | The pages are filled from page 1, and each home is used once |
| REQ-13 | `sponsored` on the card and the home's page, from the active boosts |
| REQ-14 | `GET /api/boosts` with a fixed list of roles, and row-level security for the company |
| REQ-15 | The search has only live listings, as today. The boost's end time never changes |
| REQ-16 | No code gives money back. Pausing, leasing and ending don't touch the invoice |
| REQ-17 | The event `BoostStarted` is written with the payment. Workflow notifies each administrator once |
| REQ-18 | The boost job writes `BoostEndsSoon` once, 24 hours before the end, only for boosts that have started |
