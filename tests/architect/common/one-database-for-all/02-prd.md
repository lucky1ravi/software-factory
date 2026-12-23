# Keep every company's data to itself

## Goal
Companies trust PropertyOS with leases, payments and personal data. Nobody may see another company's data, and that includes our own team. At the same time, visitors find the live homes of all companies on one public site.

## Users
- Staff, owners, residents and vendors of a company: see only their own company's data.
- Platform administrator: our own team. Creates companies, sets plans, sends invoices and helps when something doesn't work.
- Visitor: anyone on the internet, without an account.

## Requirements

### REQ-1: Keep companies apart
Nobody sees or changes data of another company, even when a developer makes a mistake in a query.
- Source: 00-request.md, "one forgotten filter must not become a scandal"
- Screen: no
- REQ-1.a: Given a new report whose query has no filter for the company, when staff of company A open it, then they see no data of company B.
- REQ-1.b: Given a login of company A, when it asks for a lease of company B by its number, then the answer doesn't say whether that lease exists.
- REQ-1.c: Given 400 companies, when a new version changes a table, then the change takes less than 10 minutes for all of them.

### REQ-2: Keep our own team out
A platform administrator can't open a company's leases, payments, people or documents.
- Source: 00-request.md, "our own people must not read them either"
- Screen: no
- REQ-2.a: Given a platform administrator, when they call the address of a company's leases directly, then it's refused.
- REQ-2.b: Given a new feature with company data, when a developer forgets to think about our own team, then a platform administrator still can't open it.

### REQ-3: Help with a lost email
A platform administrator can find out whether an email to a resident was sent, without reading personal data for no good reason.
- Source: 00-request.md, "support has to see whether an email went out"
- Screen: yes
- REQ-3.a: Given a list of sent emails, when a platform administrator opens it, then they see the time, the company and the result, but neither the full address nor the subject.
- REQ-3.b: Given one email, when a platform administrator really needs the full address, then they can see it, and the company can find out later who looked, when and why.

### REQ-4: Show live homes to everyone
Visitors see the live listings of all companies, with filters, and nothing else.
- Source: 00-request.md, "one site with the homes of everybody"
- Screen: yes
- REQ-4.a: Given live listings of two companies, when a visitor searches, then both appear in one list.
- REQ-4.b: Given a listing that isn't live, or a company that is suspended, when a visitor searches or opens the address directly, then nothing of it is shown.
- REQ-4.c: Given a listing, when a visitor looks at the answer of the server, then it has no internal numbers of the company or the owner.
- REQ-4.d: Given a developer who adds a column with private data to a table, when a visitor searches, then this column isn't in the answer.

## Must stay the same
- What each role sees inside its own company.

## Out of scope
- Moving to another database product.
- Encrypting single columns.

## Later
- None
