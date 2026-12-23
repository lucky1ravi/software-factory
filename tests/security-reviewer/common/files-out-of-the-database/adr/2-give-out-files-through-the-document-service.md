# 2. Every file still goes through the document service

Status: proposed

## Context
REQ-2 says that a copied link to a lease must not work without a login, and that each look at a document is in the audit log. S3 can give out files directly with links that work for a short time. Today the document service checks and gives out every file. Photos are opened about 90,000 times a month, which is about 2 a minute on average.

## Decision
The document service checks the role and the company, writes the look into the audit log, reads the file from S3 and passes it on. The browser never gets an address in S3.

## Alternatives considered
The costs are only what each option adds for giving out files. Traffic to visitors is paid today already.

| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| **Through the document service (chosen)** | $0.04 for 100,000 reads | Large files keep the service busy | Chosen |
| Links to S3 that work for a few minutes | $0.04 for 100,000 reads | Anyone with a copied link can open the lease until the link ends | REQ-2.b fails, even if it's only for a few minutes. It would take work off the service |
| Links for photos only, and the service for documents | $0.04 for 100,000 reads | Two ways with different rules, and a document can end up on the wrong one | It would speed up photos, but 2 looks a minute don't need it |

## Consequences
- Good: the checks and the audit log stay in one place, as today.
- Good: a copied link is refused without a login, from the first second.
- Good: the front end doesn't change.
- Bad: the document service carries all file traffic, as today. With many more visitors, it may need more containers.
- Bad: each new file takes one more step inside AWS, from S3 to the service, so opening it can be a little slower.
