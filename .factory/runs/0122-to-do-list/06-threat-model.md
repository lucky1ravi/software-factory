# Threats: To-do list

## In short
The design is safe for what it does: there is no server, sign-in or shared data, and the tasks never leave the browser. I found no High or Medium threat. Two Low points concern the AWS account: the rights of the release login and an unnoticed bill.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| Web address (CloudFront) | Everyone | The page's files. A visitor sees only the list of their own browser | 2 |
| S3 bucket with the built files | CloudFront reads, the release job writes | The code that runs on the person's device | None: private, and only CloudFront can read it |
| Title and date fields | The person at this browser | Their own list | None: nothing typed is shown to anyone else |
| IndexedDB database `todo-list`, store `tasks` | The page, and anyone who uses the same browser profile | Titles and due dates | None: no sign-in was decided, and the data model states who can read them |
| The page open in two tabs | The person | The same list | None: each change is one transaction on the saved state |
| GitHub Actions build and test jobs | Our own team | A test browser on the build machine | None: no access to AWS |
| GitHub Actions release job | Our own team, after approval | The bucket and the CloudFront distribution | 1 |
| Terraform and its state | Our own team | Settings of the bucket and distribution | None: this design puts no secret or personal data there |

No calls under "## API": the design has none. It also has no uploads, links in emails, calls from other systems or jobs that run by themselves.

## Threats

### 1. Low: The release login could have more rights on the distribution than a release needs
- Where: "Release" in `05-architecture.md`, the AWS login of the release job
- Kind: Gain rights
- How: Someone who takes over the release job, for example through a tampered package or action that runs in it, uses its login. The design limits it to this distribution but doesn't name the allowed actions. With rights to change or delete it, they could remove the security headers, or remove the address, and the saved tasks would be out of reach. Terraform's refusal to delete doesn't stop a direct call to AWS.
- Fix: Allow the login only to upload to the bucket and to create an invalidation on this distribution, if a release needs one. No right to change or delete the distribution, or to change the bucket's settings.
- Test: Given the release login, when it tries to update or delete the distribution, then AWS answers "access denied".

### 2. Low: A bot can raise the bill without anyone noticing
- Where: Web address (CloudFront)
- Kind: Block the service
- How: A stranger who has the address downloads the files over and over. We pay for the traffic and requests, and the design has no alarm, so it shows up only on the bill.
- Fix: Set an AWS Budgets alert with a small monthly amount that emails whoever manages the account.
- Test: Given the Terraform plan, when it is read, then it has a budget alert with a recipient, or the account already has one.

## Handled well
- The security policy allows only the page's own script and style, and sets `connect-src`, `form-action`, `base-uri` and `frame-ancestors` to `'none'`. Keep it as a header from CloudFront.
- The AWS login is short-lived and only for the release job on the main branch with a person's approval. Build and test jobs have none. Enforce the branch and approval limit in what AWS trusts, not only in the workflow file, which anyone who can push a branch can edit.
- The bucket is private and only CloudFront can read it.
- All files come from one address at loading: no analytics, fonts or parts loaded later.
- Damaged data is never deleted, repaired or overwritten by the page.
