# Handover: a Loan Calculator for home, car and personal loans, and for what you can afford

## For users
- Choose **Home loan**, **Car loan**, **Personal loan** or **Affordability** at the top.
- For a loan, set the amount, the yearly rate and the number of years, by typing or by slider. You see the monthly instalment, total interest and total payment, a pie chart of principal against interest, and a year-by-year table.
- For Affordability, enter the instalment you can pay each month, a rate and years. You see the loan amount it pays for.
- You can download a home, car or personal loan as a PDF or an Excel file. Affordability has no download.
- If an entry is wrong, a message by the field says what is allowed, and no results show until you correct it.
- Nothing you enter is kept. After a reload the opening values come back. There is no sign-in, so anyone who has the address can open the page.
- All results are estimates, not a loan offer. They assume one fixed rate and equal instalments paid at the end of each month, with no fees, taxes, insurance or prepayments.

| Calculator | Amount | Yearly rate | Years | Opens with |
| --- | --- | --- | --- | --- |
| Home loan | ₹1,00,000 to ₹2,00,00,000 | 5% to 20% | 1 to 30 | ₹25,00,000, 8.5%, 20 years |
| Car loan | ₹1,00,000 to ₹50,00,000 | 5% to 20% | 1 to 7 | ₹8,00,000, 9.5%, 5 years |
| Personal loan | ₹50,000 to ₹40,00,000 | 8% to 30% | 1 to 5 | ₹5,00,000, 14%, 3 years |
| Affordability | instalment ₹1,000 to ₹5,00,000 | 5% to 20% | 1 to 30 | ₹25,000, 8.5%, 20 years |

## How to show it
1. Open the page. **Home loan** shows ₹21,696 a month, ₹27,06,939 total interest and ₹52,06,939 total payment.
2. Type `3000000` as the loan amount and press Tab. It shows as 30,00,000, with ₹26,035 a month and ₹62,48,327 total payment.
3. Scroll down to the pie chart and the **Year by year** table. The table has 20 years and ends at a balance of ₹0.
4. Type `25` as the yearly rate. A message says "Enter a rate from 5% to 20%, with up to 2 decimals." and the results go. Type `8.5` and they come back.
5. Click **Download PDF**, then **Download Excel**. You get `home-loan.pdf` and `home-loan.xlsx`.
6. Click **Car loan**. It shows ₹16,801 a month and ₹10,08,089 total payment.
7. Click **Affordability**. ₹25,000 a month pays for a loan of ₹28,80,771.

## How to run it
The files we have don't show that the page has been put online yet. The commands below were not run while writing this handover.

**On your computer** (Node 22):

| Command | What you should see |
| --- | --- |
| `cd frontend && npm ci && npm run dev` | A local address to open in the browser |
| `cd frontend && npm ci && npm test && npm run build` | All tests pass (67 at the last recorded run) and the build ends without errors |
| `cd ../e2e && npm ci && npx playwright install chromium && npx playwright test` (after the line above) | The browser test passes. It has not been run on this version |

**Online (AWS).** There is no database, server program or scheduled job. Follow `infra/README.md`. You need an AWS account, Terraform 1.9 or newer, the AWS CLI signed in, the `gh` tool and admin rights on the GitHub repository.

1. Wait for the check `tests` on the newest commit of `main` to be green, and note the full commit.
2. Staging: make an S3 bucket for Terraform's state in `ap-south-1`, with versioning on and no public access. Run `gh api repos/OWNER/NAME/actions/oidc/customization/sub` and copy `sub_claim_prefix`. In `infra/`, copy `example.tfvars` to `staging.tfvars` and fill it in.
3. Run `terraform init -backend-config="bucket=YOUR-BUCKET" -backend-config="key=NAME/staging.tfstate"`, then `terraform apply -var-file=staging.tfvars`. The list should only add things. When done, it prints `address`, `release_role`, `bucket` and `distribution`.
4. In GitHub, make the environment `staging` with `AWS_REGION` (`ap-south-1`), `AWS_RELEASE_ROLE`, `AWS_BUCKET`, `AWS_DISTRIBUTION` and `PRODUCT_URL`. Leave `SKIP_STAGING` unset. Then Actions, Release, Run workflow from `main` with the commit. The run turns green, including "Check that the product answers".
5. Check staging by hand (see "What is not done").
6. Production: the same with `production.tfvars` (`environment = "production"`, `create_github_provider = false`) and a GitHub environment `production`. Start with `terraform init -reconfigure -backend-config="bucket=YOUR-BUCKET" -backend-config="key=NAME/production.tfstate"`, do not migrate the staging state, then `terraform apply -var-file=production.tfvars`. Release the same commit.

Running a set-up step again after it failed half-way has not been tried. Read the list Terraform shows before you answer yes.

**To go back.** After the first release there is no earlier version: in CloudFront, choose Disable on the production distribution (`loan-calculator-production`), and Enable to return. Later, run the Release workflow with the commit of the last good release. Do not run `terraform destroy`.

**To watch.** No alarms are set up. Look at the AWS bill: under US$ 1 a month is expected, and over US$ 5 is a reason to look at CloudFront traffic.

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| No results, chart or table, and a field marked in red | An entry is empty, not a number or out of range. Rates take at most 2 decimals, years must be whole | Correct the field as its message says |
| "No PDF file was made" or "No Excel file was made" | An entry is wrong | Correct the field marked in red, then download again |
| My entries are gone | The page was reloaded. This is intended | Enter them again, or download the file before leaving |
| The slider is not exactly at the typed value | The value lies between two slider steps. The typed value is used | Nothing |
| A yearly column differs from the total by a few rupees | Each figure is rounded on its own | Nothing |
| Affordability shows more than ₹2,00,00,000 | Intended: the home loan limit does not apply there | Nothing |
| A downloaded file asks for repair, or shows ₹ or the digit grouping wrongly | The files have not yet been tried in real viewers | Note the program, the loan and the entries, and report it |
| The address does not open 15 minutes after a green release | The release or hosting failed | Go back as above |

## What is not done
**To check before real use** (none of this has been done):
- Look at all four calculators in a real browser at 360 pixels wide (no sideways scrolling) and at 1366 pixels (nothing cut off or overlapping), also with the largest and with wrong entries.
- Open the PDF and Excel files of the home (30 years), car (7 years) and personal loan (5 years): PDFs in Chrome, Adobe Reader and on an iPhone, Excel files in Microsoft Excel and Google Sheets.
- Compare the screens and files with the page you attached: none of its name, text, logo or styling, and nothing blue.
- Check that the browser console shows no errors.

**Known to be missing**
- With the keyboard, the focus ring on the tab of the current calculator is white on a near-white background and can't be seen.
- The browser test opens only the first screen and checks its accessibility. The other calculators are not covered by it.
- There is no automatic test for speed, page size or screen widths.
- No budget alert or other alarm.
- Recommended at set-up: limit both GitHub environments to the `main` branch.
- When going back to an earlier commit, pick one that was released through staging while it was the newest on `main`.

**Left out on purpose:** a link that shares a calculation, articles and comments, a phone app, a widget, fees, taxes, insurance, prepayments, changing rates, instalments paid in advance, other calculators on the attached page, and other countries or currencies.

**Old mistakes in documents:** none found in the documents we looked at (`README.md` and `infra/README.md`). We could not list the app's folder, so there may be documents we did not see.

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | The opening paragraph now says what the app does, instead of calling it a start for a new product |
