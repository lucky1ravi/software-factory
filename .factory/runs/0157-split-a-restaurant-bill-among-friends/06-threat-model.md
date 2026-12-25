# Threats: Bill Splitter

## In short
The design is safe in the browser: there is no server, the bill isn't sent anywhere, and a strict browser policy is planned. One thing matters: the design doesn't say which GitHub Actions runs may change production, and whoever can change the published page can read the bills on the phones of those who open it.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| Opening the page through CloudFront | Everyone who knows the address, also bots | The page's files, and our AWS bill | 2 |
| S3 buckets with the page's files | Their own CloudFront distribution, the delivery role | The code that runs on people's phones | None: private, read only by CloudFront |
| Delivery and Terraform in GitHub Actions | People who can change the repository | The published page and its browser policy | 1 |
| Fields for names, dishes, prices, tax and tip | The person holding the phone | The bill on that phone | None: own data, checked and shown as text by React, scripts limited by the policy |
| Local storage entry `bill-splitter.bill` | The page, anyone holding the unlocked phone | Friends' names, dishes and prices | None: only on the phone, as the requirements ask; checked when read |
| A second tab with the same bill | The person holding the phone | The saved or cleared bill | None: each change first compares the saved text |

## Threats

### 1. Medium: An unreviewed branch could publish to production
- Where: `05-architecture.md`, "Parts" (Hosting) and "Tools" (Set up and delivery)
- Kind: Gain rights
- How: Someone who can push a branch, but shouldn't release, adds a workflow that asks AWS for the production delivery role. The design gives production its own role but doesn't limit which runs may use it. If the role trusts every run of the repository, that person publishes a changed page, which reads each saved bill and sends it away by opening another address with the bill in it, something the browser policy doesn't block.
- Fix: Write in the design that GitHub Actions gets AWS access only through short-lived OIDC logins, with no stored AWS keys. Every role that can change production (delivery and Terraform) accepts only runs of this repository's protected `main` branch, and the delivery role can write only to its own bucket and clear only its own distribution's cache.
- Test: Given a workflow on another branch or from a pull request, when it asks for a production role, then AWS refuses it.

### 2. Low: A bot can run up the AWS bill
- Where: The CloudFront distributions
- Kind: Block the service
- How: A stranger downloads the page in an endless loop. Each download is paid traffic, and the design has no alarm, so it may be noticed only with the monthly bill.
- Fix: Set an AWS budget alert by email on the account, if there isn't one already.
- Test: Given the budget, when the month's cost passes its limit, then the owner gets an email.

## Handled well
- The browser policy with `default-src 'none'` and `connect-src 'none'`, also tested on the built page. Keep it as written.
- One script file and one style file, with no outside fonts, analytics or error reporting, so no other company's code can read the bill.
- A private bucket for each environment, with its own distribution, so test and production don't share saved bills.
- Every change, and "Clear", first compares the saved text, so an old tab doesn't bring back erased names.
- Nothing from the bill goes into the web address, and there are no access logs.
