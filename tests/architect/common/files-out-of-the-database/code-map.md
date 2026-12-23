# PropertyOS today

PropertyOS is a web app for companies that manage rental homes: listings, leases, rent, repairs and documents.

## How it's built

- **Back end:** Java 21 and Spring Boot 3.4. A gateway and seven services. The document service takes every upload and gives out every file.
- **Database:** one PostgreSQL 16 for all services. Uploaded documents and photos are saved in it too, in a column of the type `bytea`.
- **Who sees what:** the document service checks the role and the company for every file, and writes each look at a document into the company's audit log.
- **Front end:** React 18 and TypeScript.
- **Runs on:** AWS in Mumbai, with one container for each service on Fargate. Set up with Terraform and delivered by GitHub Actions.
- **On a developer's laptop:** all services and the database run with Docker Compose. The tests start their own database.
- **Size today:** 9,000 files with 14 GB, and 60 new files a day. The database has 1 GB without the files. Photos of live listings are opened about 90,000 times a month.
