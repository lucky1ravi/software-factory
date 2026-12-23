# PropertyOS today

PropertyOS is a web app for companies that manage rental homes. Every company has its own separate data. This map was made by hand from commit `ebed64d` of the branch `develop` (5 November 2026), mostly from `docs/PRODUCT.md`.

## People

- **Platform administrator:** runs PropertyOS itself: companies, plans, prices, product defaults, subscription payments, service health, delivery log, enquiries and the shared amenity list. Never sees a company's leases or payments.
- **Company administrator:** everything in the company, including users, roles, settings, branding, webhooks and the PropertyOS subscription.
- **Property manager:** the whole portfolio. Approves repairs up to a higher amount than others.
- **Broker:** the properties assigned to them, the broker cockpit and opportunities.
- **Leasing agent:** listings, leads, tours and applications. Can't approve.
- **Accountant:** invoices, payments, deposits, owner statements and tax.
- **Owner:** only their own properties, leases, statements and reports. Approves expensive repairs.
- **Resident:** only their own lease, balance, repairs and messages.
- **Vendor:** a contractor who sees only the jobs of their own firm.
- **Visitor:** anyone on the internet. Needs no account.

A company administrator can change what each role may do, for every feature and action.

## What it does

- **Plans:** Starter, Growth and Enterprise. The plan decides which features a company has. The platform administrator can switch a feature for one company. Growth adds the vendor portal, automation rules, AI assistant, renewals, preventive maintenance, messaging, e-signature, campaigns and webhooks. Enterprise adds the broker cockpit and opportunities. Companies get a monthly invoice: units times the plan's price, but at least the plan's minimum.
- **Portfolio:** owners, properties and units, with photos. AI checks the photos. Amenities are picked from a shared list, and a company can add its own.
- **Listings:** Draft, AI review (Flagged if there is a problem), Live, Paused, Leased. AI helps to write them and looks for wording that breaks fair-housing law.
- **Public homes site:** shows the live listings of all companies, by property or home by home. It has filters, sorting and pages, and the search stays in the address. Visitors can ask a question, ask for a tour or apply.
- **Boosts:** a company pays to show a live listing higher for 7, 14 or 30 days. It is labelled "Sponsored". Only a set share of a results page can be boosted.
- **Leads, tours, applications:** an application is Submitted, Screened, in Owner review, and then Approved, Rejected or Withdrawn.
- **Campaigns:** follow which ad or website brings leads, tours and applications, and what each lead costs.
- **Leases:** Draft, Sent, Tenant signed, Active, Renewal offered or Notice given, Ended, Closed.
- **Payments:** rent invoices are made every night, with late fees and autopay. There are also collections, deposits, owner statements and US tax forms (1099, W-9).
- **Repairs:** residents and staff report them with photos, and AI suggests the category and urgency. A repair above the owner's or manager's limit waits for approval. Then it's assigned, scheduled, done, checked and closed. There are also plans for regular maintenance.
- **Ratings:** residents rate their home. Staff, owners and residents rate vendors. Staff can reply, and some roles can hide a comment.
- **Documents:** versions, lists of what a lease file must have, a photo review, and e-signature with reminders.
- **Emails and notifications:** in the app and by email, following each person's preferences and quiet hours. The delivery log shows what was sent, with personal details masked. A one-time password is never kept.
- **Webhooks:** send five kinds of events to other systems, signed and with repeated tries.
- **Reports, automation rules, deadlines and alerts:** 14 reports, a library of ready-made rules, and reminders for dates such as the end of a lease.
- **AI tools:** an assistant that only acts after a person confirms, lease summaries, and checks for unusual numbers. Everything also works without an AI model.
- **Branding:** each company has its own name, colours, logo and contact details, also on invoices.
- **Audit log:** records who changed what in each company.

## The menu

- **Company:** Home, Messages, Broker cockpit, Portfolio, Leasing, Payments, Maintenance, Files and documents, AI tools, Reports, Opportunities, Deadlines and alerts, Automation rules, Workflow designer, Administration (users and roles, configuration, subscription, webhooks, audit log).
- **Platform administrator:** Platform, Company usage, Enquiries, Plans, Features, Product defaults, Amenities, Subscription payments, Listing boosts, Service health, Delivery log, Audit log.

## Known gaps

- Payments, text messages, and credit and background checks are simulated. No real money moves.
- There is a web app that also works on phones, but no app from an app store.
- Archived records can be restored, but there is no screen for it.
- Automation rules keep running for a company that is suspended.

## How it's built

- **Backend:** Java 21 and Spring Boot 3.4. A gateway and seven services: identity, leasing, billing, maintenance, workflow, ai and document. Each owns its part of one PostgreSQL database, and the database itself keeps companies apart (row-level security). Services tell each other about changes through events.
- **Front end:** React 18, TypeScript and Tailwind. One shell and seven parts that are built separately, with shared components in `frontend/packages/ui`.
- **Rules live in settings:** fees, limits, notifications, branding and prices are settings, not code.
- **Tests:** unit, integration and whole-system tests (at least 90% of the lines), about 360 browser tests, and load tests.
- **Runs on:** AWS Fargate with Terraform, through GitHub Actions. Every merge to `develop` goes live.
