# Threats: Loan Calculator

## In short
The design is safe for what it does: it has no server program, database, sign-in or call of its own, and it keeps and sends none of the entries. I found no High or Medium threat. The one point worth knowing is that strangers could run up the hosting bill, and nothing in the design would report it.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| Public CloudFront address | Anyone who has the address, also bots | The page's files | 1 |
| Fields and sliders | The person at the browser | Memory of their own page | None: checked as numbers, shown only to that person |
| Web address part such as `#car` | Anyone who sends someone a link | Which calculator opens | None: holds only a calculator's name, never an entry |
| PDF and Excel download | The person at the browser | A file on their own device | None: made from their own checked numbers and fixed text |
| Private S3 bucket | CloudFront, the release job | The page's files, with old versions | None: not public, and holds no private data |
| Release job in GitHub Actions | The main branch | Upload to the live bucket | None: short-lived login, no stored AWS key, tests can't reach the bucket |
| Terraform state (stored) | Whoever sets up the hosting | The description of the hosting | None: the design has no passwords or keys to put in it |

## Threats

### 1. Low: A stranger can run up the bill without anyone noticing
- Where: Public CloudFront address
- Kind: Block the service
- How: Someone who has the address downloads the page's files over and over with a script. Each extra GB costs about US$ 0.11 (`05-cost-estimate.md`), and the design has no alarm, so it would show only on the bill.
- Fix: None is needed. If wanted, add an AWS budget alert by email in Terraform, for example at US$ 5 a month.
- Test: Given the budget alert is set up, when the Terraform plan is read, then it has a monthly budget with an email to the owner.

## Handled well
- The page sends no entry anywhere, and a security header blocks sending. Keep that header.
- No cookies, browser storage or visitor statistics, and the web address never holds an entry.
- The S3 bucket is private and is reached through CloudFront.
- Only the release job of the main branch may upload, with a short-lived login and no stored AWS key. Test runs have no access to the live bucket.
- A wrong entry gives no result and no file, and a download checks the entries again.
