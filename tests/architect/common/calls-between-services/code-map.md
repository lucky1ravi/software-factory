# PropertyOS today

PropertyOS is a web app for companies that manage rental homes: listings, leases, rent, repairs and documents.

## How it's built

- **Back end:** Java 21 and Spring Boot 3.4. A gateway and seven services: identity, leasing, billing, maintenance, workflow, ai and document. The services call each other directly over HTTP, for example to show a resident's balance next to the lease.
- **Database:** one PostgreSQL 16. Each service owns its own tables in it.
- **Front end:** React 18 and TypeScript. All its calls go through the gateway.
- **Runs on:** AWS in Mumbai. One container for each service on Fargate behind a load balancer. Fargate replaces a container when its health check fails, and the load balancer sends calls only to containers that are ready. The health check of today is the same for both: it asks the database and all other services.
- **Logs:** every service writes its own log to CloudWatch.
- **Team:** 3 developers, who also run it.
- **Size today:** 40 companies, 300 staff and 5,000 residents. About 40 calls a second at the busiest time.
