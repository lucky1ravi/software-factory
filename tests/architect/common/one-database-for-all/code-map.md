# PropertyOS today

PropertyOS is a web app for companies that manage rental homes: listings, leases, rent, repairs and documents.

## How it's built

- **Back end:** Java 21 and Spring Boot 3.4, with seven services. They read and write with plain SQL, about 400 queries in all.
- **Database:** one PostgreSQL 16. Almost every table has a column `org_id` with the company, and the queries filter by it. New reports and features add about 10 queries a month.
- **Logins:** a login carries the person's company and role. Owners, residents and vendors see only what belongs to them.
- **Our own team:** has logins of its own, which are checked only by the menu: it hides what the team shouldn't open.
- **Emails and SMS:** the workflow service saves each one with its recipient, subject and result.
- **Audit log:** every company has one, and its administrator can read it.
- **Runs on:** AWS in Mumbai. Set up with Terraform and delivered by GitHub Actions.
- **Team:** 3 developers, who also run it.
- **Size:** 40 companies today and 400 planned for next year, with 300 GB of data at most.
