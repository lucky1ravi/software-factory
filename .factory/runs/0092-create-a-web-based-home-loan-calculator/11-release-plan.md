# Release: a new Loan Calculator web page (home, car, personal and affordability, with PDF and Excel downloads)

## In short
This is the first release: a web page that works entirely in the browser, with no server program, database or stored entries. Risk is low for the figures, but the page has not been looked at in a real browser and the downloaded files have not been opened in a real viewer, so check both on staging first. There is no earlier version to return to: going back means switching the CloudFront address off, and no data is lost.

## What people notice
- The owner: gets a new address and can use the four calculators. No sign-in.
- Anyone else who has the address: can open it too (REQ-14).

## Before
- [ ] Nothing in the run's files shows that the app is already running. If AWS and GitHub are already set up for it, skip the setup in steps 2 and 5 and check the settings only. (Releaser)
- [ ] An AWS account, Terraform 1.9 or newer, the AWS CLI signed in, the `gh` tool, and admin rights on the GitHub repository. (Releaser)
- [ ] The merged code is on `main` in GitHub. (Releaser)
- [ ] Devices and programs for the file check: Chrome, Adobe Reader, an iPhone, Microsoft Excel and Google Sheets. (Owner)

## Steps
1. In GitHub, open the newest commit on `main` and wait for the check `tests`. It runs `npm ci --no-audit --no-fund && npm test && npm run build` and then the browser journey with its accessibility check. The journey has not been run on this code. All tests pass = go on; anything red = stop. Note the full 40-character commit.
2. Set up staging, following `infra/README.md`:
   - Make an S3 bucket for Terraform's state, with versioning on and no public access.
   - Run `gh api repos/OWNER/NAME/actions/oidc/customization/sub` and copy `sub_claim_prefix`.
   - In `infra/`, copy `example.tfvars` to `staging.tfvars` and fill in `github_subject`. Add `create_github_provider = false` if the AWS account already trusts GitHub.
   - Run `terraform init -backend-config="bucket=YOUR-BUCKET" -backend-config="key=NAME/staging.tfstate"`, then `terraform apply -var-file=staging.tfvars`. Read the list; it should only add things. Answer yes. It works when the outputs `address`, `release_role`, `bucket` and `distribution` appear.
   - In GitHub, under Settings, Environments, make `staging` with `AWS_REGION` (`ap-south-1`), `AWS_RELEASE_ROLE`, `AWS_BUCKET`, `AWS_DISTRIBUTION` and `PRODUCT_URL` (the `address` output). Leave `SKIP_STAGING` unset.
3. Actions, Release, Run workflow from `main`: environment `staging`, version = the commit from step 1. It works when the run is green, including "Check that the product answers".
4. Check staging by hand. Stop if anything fails.
   - Home loan opens with ₹21,696 a month, ₹27,06,939 interest and ₹52,06,939 total. Car loan: ₹16,801 and total ₹10,08,089. Personal loan: ₹17,089 and total ₹6,15,197. Affordability: ₹28,80,771.
   - The browser console shows no errors, in particular none about "Content Security Policy". The tab icon is plum and nothing is blue.
   - At 360 pixels wide, also with ₹2,00,00,000, 20% and 30 years, the page does not scroll sideways. At 1366 pixels nothing is cut off or overlapping.
   - Download the PDF and Excel files of the home (30 years), car (7 years) and personal loan (5 years). Open the 3 PDFs in Chrome, Adobe Reader and on an iPhone, and the 3 Excel files in Microsoft Excel and Google Sheets. All 15 openings work with no warning or repair message, ₹ shows, and Excel groups by lakh and crore.
   - Compare each screen with the attached page: none of its name, text, logo or styling.
   - Try the way back once: do Undo step 1 on the staging distribution, then choose Enable and see the page again.
5. Set up production as in step 2, with `production.tfvars` (`environment = "production"` and `create_github_provider = false`, as GitHub is trusted by now) and a GitHub environment `production` with its own five values. In the same folder, start with `terraform init -reconfigure -backend-config="bucket=YOUR-BUCKET" -backend-config="key=NAME/production.tfstate"`. Do not choose to migrate the staging state. Then run `terraform apply -var-file=production.tfvars`; the list should only add things.
6. Actions, Release, Run workflow: environment `production`, the same commit. It works when the run is green.
7. Open the production address in a browser that never visited it. The home loan shows with ₹21,696 and no sign-in. Give the address to the owner.

## Database
No change. There is no database.

## Servers
| What | What happens | Why |
| --- | --- | --- |
| Private S3 bucket, CloudFront with security headers, GitHub release role (for staging and for production) | Created from the existing files in `infra/`. This plan changes none of those files | The app does not appear to run anywhere yet |

## Watch
No alarms are set up, so these are checks by a person: after the release, and then when using the app.

| What | Normal | Go back when |
| --- | --- | --- |
| The production address | The page opens with the home loan | It still does not open 15 minutes after a green release |
| Opening figures | ₹21,696, ₹27,06,939, ₹52,06,939 | Any of them differs by ₹1 or more |
| Downloaded files | Open without warnings; same figures as the screen | A file does not open, needs repair or shows other figures |
| AWS bill | Under US$ 1 a month (estimate: at most US$ 0.42) | Over US$ 5 a month: look at CloudFront traffic, and switch off if it is strangers |

These are intended and no reason to go back: no results while an entry is wrong, opening values after a reload, a yearly column that differs from the total by a few rupees, and an affordability loan above ₹2,00,00,000.

## Undo
1. First release: in the AWS console, open CloudFront, select the production distribution (comment `loan-calculator-production`) and choose Disable. The address stops serving the page once the change is deployed, usually within minutes (not measured). Nothing is lost. To return, choose Enable. A later `terraform apply` also enables it again. Do not run `terraform destroy`.
2. Later releases: Actions, Release, Run workflow with version = the full commit of the last good release, to `production`. That commit has already passed `tests` and staging. It rebuilds and uploads the page; nothing is lost. An open tab keeps its version until it is reloaded.

## Afterwards
- After the second release, try Undo step 2 once on staging.
- If wanted, add an AWS budget alert by email (threat 1, Low). It is not part of this release.
- The design's targets for speed, page size (300 KB) and screen widths have no automatic test among the files read for this plan. Add them in a later change.
