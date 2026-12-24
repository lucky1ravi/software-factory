# Design: Loan Calculator

## In short
We build one web page with four calculators. All the work, also making the PDF and Excel files, happens in the user's own browser. There is no server program and no database, so nothing that is entered leaves the device. The page's files sit in Amazon S3 in Mumbai and reach the user through CloudFront, for less than 1 US cent a month with the expected use. The likeliest thing to go wrong is a downloaded file that one viewer opens and another doesn't, because we write these files with our own code.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| The page | React with TypeScript, Vite and Tailwind | Our standard |
| Pie chart | SVG drawn by the page itself | The approved prototype already does it this way, so no chart library is needed |
| PDF and Excel files | Our own code in the page | The files are small and always look the same (adr/2-write-the-files-with-our-own-code.md) |
| Runs on | A private S3 bucket behind CloudFront | Our standard for a front end |
| Set up with | Terraform | Our standard |
| Delivered by | GitHub Actions | Our standard |
| Tests | Playwright, for the page and for the calculation code | Our standard, and one tool covers both |

Java, PostgreSQL, Fargate, SES and Secrets Manager from our standards are not used. No requirement needs them.

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| Page | Doesn't exist | Shows the four calculators as in `prototype/index.html`. Holds the entries of each one in memory |
| Settings | Doesn't exist | One list with the name, limits, slider steps and opening values of each calculator |
| Entry check | Doesn't exist | Turns the typed text into a number, or gives the message with the allowed range |
| Loan calculation | Doesn't exist | Works out the results and yearly rows, or the loan amount for an instalment. Knows nothing about the screen |
| File writer | Doesn't exist | Makes the PDF and the Excel file from the same result that the screen shows |
| Hosting | Doesn't exist | The S3 bucket, CloudFront and the security headers, described in Terraform |

Decision records:
- `adr/1-do-all-the-work-in-the-browser.md`
- `adr/2-write-the-files-with-our-own-code.md`

## Main flow
```mermaid
sequenceDiagram
  actor Owner
  participant CloudFront
  participant Page as Page in the browser
  Owner->>CloudFront: Open the address
  CloudFront-->>Page: The page's files
  Page-->>Owner: Home loan with opening values and results
  Owner->>Page: Change an entry
  Page->>Page: Check all entries of this calculator
  alt All entries are right
    Page->>Page: Calculate
    Page-->>Owner: Results, chart and yearly table
    Owner->>Page: Download PDF or Excel
    Page-->>Owner: File made from the same result
  else An entry is wrong
    Page-->>Owner: Message by the field, no results
    Owner->>Page: Download PDF or Excel
    Page-->>Owner: No file, a message, and the cursor in the wrong field
  end
```

**The calculation.** `r` is the yearly rate divided by 1200, and `n` is the years times 12.
- Instalment = amount × r × (1 + r)ⁿ ÷ ((1 + r)ⁿ − 1)
- Total payment = unrounded instalment × n. Total interest = total payment − amount
- Yearly rows: go through the months. Interest is the balance × r, and the rest of the instalment is principal. Add up 12 months for each row.
- Loan for an instalment = instalment × (1 − (1 + r)⁻ⁿ) ÷ r

**The entry check.** The rules are those of the prototype.
- Amount and instalment: remove commas, then allow only digits.
- Rate: digits, with at most 2 decimals. Length: digits only.
- Then compare with the limits. Both ends are allowed.

**The files.** The names are `home-loan`, `car-loan` and `personal-loan`, with `.pdf` or `.xlsx`. The contents and their order are those of the two file views in the prototype.
- PDF: one A4 page. The longest table has 30 rows and fits. The text is real text, not a picture.
- Excel: one sheet. Amounts, rate and length are numbers. Amounts are whole rupees with Indian grouping.

## API
None

## Easy to get wrong
- **One result for everything:** the screen and both files use the same result and the same rounding. No part calculates again. This keeps the figures equal (REQ-9.a, REQ-10.a).
- **Rounding too early:** keep all amounts unrounded and round only when showing or writing them. Set the last year's balance to exactly 0, or it may show as "-0".
- **The rupee sign in the PDF:** the fonts built into every PDF viewer don't have ₹. The file carries its own drawing of this one sign, and links it to the character so that copying and searching work.
- **Indian grouping in Excel:** Excel groups by thousands. The number format needs its own steps for lakhs and crores, so that 25,00,000 shows as on the screen. Make the columns wide enough for ₹2,00,00,000 at 20% and 30 years, and write 8.5% and 14% without extra zeros.
- **Browsers that remember fields:** Firefox can put typed text back after a reload. Switch this off for each field, and always fill fields from the opening values (REQ-15.a).
- **Nothing kept or sent:** use no cookies, no browser storage and no visitor statistics. The web address holds only the calculator's name, such as `#car`, never an entry. The security header lets the page load only its own files and send data nowhere. CloudFront and S3 access logs stay off.
- **Slider steps:** a rate of 8.53% or an amount of ₹30,12,345 lies between two steps. The slider goes to the nearest step, but the typed value stays and is the one used.
- **Wrong entry:** its slider stays at the last right value. All results, the chart and the table go, not only the figure that depends on it. A download checks the entries again itself.
- **Download on iPhones:** Safari can lose the file if the page clears it from memory at once. Clear it a little later.
- **No blue:** the person asked for no blue theme. Tailwind's own focus ring and the browser's sliders and text selection are blue by default, so set the prototype's plum and amber colours for them too.
- **Prototype parts that must not be built:** the "Sample data" bar, the screen list and the window that shows a file's contents. The real buttons save a file.
- **A new version while the page is open:** upload the new files under new names first and `index.html` last. Tell browsers to always check for a new `index.html`. Keep the page's code in one file, so an open page never needs an old file.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| New results after a change | Under 100 ms, and never over the 1 second in REQ-2.b | Playwright changes each entry of a 30-year loan, with the processor slowed down 4 times |
| First opening | Entries and results show within 3 seconds on a 4G phone | Playwright with a slowed connection |
| Size of the page | At most 300 KB sent for a first visit | Measured in GitHub Actions on every build |
| Making a file | Under 1 second for 30 years | Playwright, on Chromium, Firefox and WebKit |
| Right figures | Every figure in the requirements, to the rupee, on the screen and in both files | Playwright. It reads the text in the PDF and the cells in the Excel file |
| Files that open | Every one of 6 test files (PDF and Excel for the home, car and personal loan, each at its longest length) opens in every named viewer, with 0 warnings or repair messages | Before go-live, and again when the file writer changes, a person opens the 3 PDF files in Chrome, Adobe Reader and on an iPhone, and the 3 Excel files in Microsoft Excel and Google Sheets. That is 15 openings, and all 15 must pass |
| Screen sizes | No sideways scrolling at 360 pixels, nothing cut off at 1366 pixels | Playwright on all four calculators, also with the largest amounts |
| Time it may be down | At most 1 hour a month | After a bad release, put the last good build back with GitHub Actions. Try this once before go-live |
| Data that may be lost | None, because the app keeps none | Look for cookies and stored data in the browser after use |

## What I assumed
- One person uses the app, about 100 visits a month. The estimate also covers 10,000 visits.
- The address that CloudFront gives is good enough, such as `https://<letters>.cloudfront.net`. It's secure and free. An own domain name can be added later without changing the app.
- The app runs in our AWS account, and the last two versions of Chrome, Edge, Firefox and Safari are enough.
- Messages show while the user types, as in the approved prototype. Commas are put in when the user leaves the field.
- Reloading keeps the user on the same calculator, with its opening values. The plain address opens the home loan.
- Tests run on the built page inside GitHub Actions, which has no access to the live bucket. Only the release job of the main branch may upload, with a short-lived login and no stored AWS key.
- The figures in the requirements are right. I didn't run any code here. The Playwright checks must prove them.

## Not needed now
- A server program and a database: the browser can do all the work, and nothing may be kept.
- A chart library: the chart has two parts.
- PDF and Excel libraries: see `adr/2-write-the-files-with-our-own-code.md`.
- A separate test site: there is no data to keep apart, and the built page runs the same way inside GitHub Actions.
- Alarms: no program of ours runs on a server.
- An own domain name: no requirement asks for it.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | The home loan in the settings list, with a field and a slider for each entry that share one value |
| REQ-2 | The loan calculation runs in the page on every right change, with no button |
| REQ-3 | An SVG pie chart with two labelled parts, drawn only when all entries are right |
| REQ-4 | The yearly rows of the loan calculation. The last balance is exactly 0 |
| REQ-5 | One entry check for all calculators, with a message by the field. No result exists while an entry is wrong |
| REQ-6 | The car loan in the settings list, with the same page parts. Entries of each calculator stay in memory while the page is open |
| REQ-7 | The personal loan in the settings list, with the same page parts |
| REQ-8 | Affordability in the settings list, with its own formula. It shows only the loan amount, with no upper limit |
| REQ-9 | The file writer makes the PDF from the result on the screen. It puts no date or time in, so two files are the same. It refuses when an entry is wrong |
| REQ-10 | The file writer makes the Excel file from the same result, with amounts as numbers. It refuses when an entry is wrong |
| REQ-11 | The page title and heading are "Loan Calculator". Wording and colours come from the approved prototype. A person compares each screen with the attached page before go-live |
| REQ-12 | One fixed sentence next to the results on all four calculators and in both files |
| REQ-13 | The layout of the prototype, with one column on narrow screens. Playwright tests it at 360 and 1366 pixels |
| REQ-14 | CloudFront gives the page to anyone who has the address. The app has no sign-in and no admin page |
| REQ-15 | Entries exist only in the memory of the open page. A reload starts again, and nothing is stored or sent |
