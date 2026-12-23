# PropertyOS today

PropertyOS is a web app for companies that manage rental homes. Every company has its own separate data.

## People

- **Platform administrator:** runs PropertyOS itself. Creates and suspends companies, and sets plans, prices and product defaults. Never sees a company's leases or payments.
- **Company administrator:** manages the company's users, roles, settings and its PropertyOS account.
- **Property manager, broker, leasing agent, accountant:** the company's staff. Each role has permissions for each feature, and the company administrator can change them.
- **Owner:** sees only their own properties, leases, statements and reports.
- **Resident:** sees only their own lease, balance, repairs and messages.
- **Vendor:** a contractor who sees only the jobs of their own firm.
- **Visitor:** anyone on the internet. Needs no account.

## What it does

- **Plans:** Starter, Growth and Enterprise. The plan decides which features a company has. Each month the company gets an invoice on its PropertyOS account, and pays it by card on the Subscription page. The platform administrator sees all these invoices on the Subscription payments page.
- **Portfolio:** owners, properties and units. On the property form, staff type the amenities as free text.
- **Listings:** move from Draft to AI review, Live, Paused and Leased. Only live ones are public.
- **Public homes site:** shows the live listings of all companies, with filters, sorting and pages. Every home has a card and a page of its own. Visitors can ask a question, ask for a tour or apply there.
- **Leads, tours and applications:** each enquiry on the public site becomes a lead for the company's staff.
- **Leases and payments:** e-signature, rent invoices, late fees, card payments, autopay, deposits and owner statements.
- **Repairs:** residents and staff report them with photos. Staff add an estimate, assign a vendor and schedule the job. When the work is done, staff or the resident close it. Owners can see the repairs in their own properties.
- **Notifications:** people get them in the app. Some also go out by email or SMS, depending on each person's preferences. The app doesn't show afterwards what was sent.
- **Users:** a company administrator adds a user. The app then shows a one-time password once, on the administrator's screen. The user must choose a new password at the first sign-in. An administrator can reset a password in the same way. The first administrator of a new company gets a one-time password from the platform administrator.
- **Audit log:** every company has one. It records who changed what, and the company administrator can read it.

## How it's built

- **Back end:** Java 21 and Spring Boot 3.4. A gateway and seven services: identity (users, companies, plans, settings, audit log, PropertyOS invoices), leasing (properties, listings, public search, leads, applications, leases), billing (rent, payments), maintenance (repairs, vendors), workflow (notifications, emails, SMS), ai and document.
- **Database:** one PostgreSQL 16. Each service owns its own tables in it. The database itself keeps the companies apart: each row carries its company, and row-level security hides all others.
- **Between services:** direct calls for reading. For changes, a service writes an event into the shared table `event_log` in the same transaction as the change. The other services look into it every 1.5 seconds and remember how far they are. An event can arrive twice.
- **Jobs:** each service can run its own jobs at fixed times. A lock in the database makes sure that only one copy runs.
- **Front end:** React 18, TypeScript and Tailwind, in seven parts with shared components.
- **Settings:** fees, limits and prices are settings that the platform administrator or a company can change, not code.
- **Runs on:** AWS in Mumbai, with one container for each service (0.5 vCPU, 1 GB) on Fargate behind a load balancer and CloudFront, one PostgreSQL db.t4g.micro, files in S3, emails through SES. Set up with Terraform and delivered by GitHub Actions. It costs about US$220 a month.
- **Size today:** 40 companies, 6,000 homes, 900 live listings, 300 staff and 5,000 residents. The public site has 20,000 visits a month.
