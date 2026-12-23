# PropertyOS today

PropertyOS is a web app for companies that manage rental homes in the United States: listings, leases, rent, repairs and documents.

## How it's built

- **Back end:** Java 21 and Spring Boot 3.4. A gateway and seven services: identity (users, companies, settings, audit log), leasing (properties, listings, leases), billing (rent, deposits, expenses), maintenance (repairs, vendors), workflow (rules and notifications), ai and document. Each has its own code and is delivered by itself.
- **Database:** one PostgreSQL 16. Each service owns its own tables in it, and no service reads the tables of another one.
- **Between services:** a service calls another one over HTTP when it needs something. When a lease starts, leasing calls billing to open the deposit. If billing is down at that moment, the deposit is missing, and nobody notices.
- **Rules:** late fees, limits for approvals and the hours for notifications are constants in the code. The steps of a lease and of a repair are in the code too.
- **Front end:** React 18 and TypeScript.
- **Runs on:** AWS in Mumbai, with one container for each service on Fargate. Set up with Terraform and delivered by GitHub Actions.
- **Team:** 3 developers, who also run it.
- **Size today:** 40 companies in 11 states, 6,000 homes, and about 4,000 changes a day that another service should hear about.
