# Threats: Bill Splitter

## In short
The page itself is safe: there is no server, the bill isn't sent anywhere, and a strict browser policy is planned. The earlier hole is closed, because only the protected `main` branch now gets AWS access. The new rules leave one gap: the Terraform role may change the delivery role, and so could give it more rights than the Terraform role has, or open it to outsiders.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| Opening the page through CloudFront | Everyone who knows the address, also bots | The page's files, and our AWS bill | 2 |
| S3 buckets with the page's files | Their own CloudFront distribution, their delivery and Terraform roles | The code that runs on people's phones | None: private, separate for test and production |
| Delivery job in GitHub Actions | Runs of the protected `main` branch | Files in its own bucket, its own cache | None: short-lived login, limited rights |
| Terraform job in GitHub Actions | Runs of the protected `main` branch, and the tools that run in the job | Bucket, distribution, browser policy, delivery role, state | 1 |
| Pull requests and other branches | People who can push to the repository | Build and tests only | None: AWS refuses them, `main` needs another person's approval |
| First set-up in AWS and GitHub | The AWS and repository administrators | GitHub login set-up, roles, branch protection | None: done once with their own logins |
| Fields for names, dishes, prices, tax and tip | The person holding the phone | The bill on that phone | None: own data, shown as text, scripts limited by the policy |
| Local storage entry `bill-splitter.bill` | The page, anyone holding the unlocked phone | Friends' names, dishes and prices | None: only on the phone, as required; checked when read |
| A second tab with the same bill | The person holding the phone | The saved or cleared bill | None: each change first compares the saved text |

## Threats

### 1. Medium: The Terraform role can widen the delivery role
- Where: `05-architecture.md`, "Rules for delivery and set-up", rule 6
- Kind: Gain rights
- How: A bad version of a Terraform provider or of an action runs in the test Terraform job. Rule 6 lets that role change its delivery role, so it gives this role administrator rights and a trust rule that accepts the attacker's own AWS account. The attacker then keeps access to the whole account, including production, and can publish a page that reads the bills on people's phones.
- Fix: The Terraform roles get no right to create or change any IAM role or policy. The AWS administrator creates the two delivery roles with their own login, after the first Terraform run has made the buckets and distributions; change rules 6 and 7 and the "Delivery and set-up" row to say so.
- Test: Given either Terraform role, when it tries to change the rights or the trust rule of a delivery role, then AWS refuses it.

### 2. Low: A bot can run up the AWS bill
- Where: The CloudFront distributions
- Kind: Block the service
- How: A stranger downloads the page in an endless loop. Each download is paid traffic, and the design has no alarm, so it may be noticed only with the monthly bill.
- Fix: Set an AWS budget alert by email on the account, if there isn't one already.
- Test: Given the budget, when the month's cost passes its limit, then the owner gets an email.

## Handled well
- Short-lived OIDC logins whose trust rules compare the whole subject with `main`, with no stored AWS keys and no GitHub `environment` on these jobs.
- A protected `main` that administrators can't skip either, and no AWS access for jobs that build, test or run pull request code.
- The browser policy with `default-src 'none'` and `connect-src 'none'`, also tested on the built page.
- One script file and one style file, with no outside fonts, analytics or error reporting.
- Every change, and "Clear", first compares the saved text, so an old tab doesn't bring back erased names.
