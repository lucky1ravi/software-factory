# Loan Calculator today

Calculators for loans in rupees, on one web page.

## People

- **Visitor:** anyone who opens the page. There is no sign-in.

## What it does

- **Four calculators**, each with its own address (`#home`, `#car`, `#personal`, `#afford`): Home loan, Car loan, Personal loan and Affordability. Each keeps its entries while another is shown.
- **Entries:** a box and a slider for each. Money takes commas and is shown the Indian way. A wrong entry shows a message with the limits, and no results until it is right.
- **Limits:**
  - Home loan: amount ₹1,00,000 to ₹2,00,00,000; rate 5% to 20%; 1 to 30 years. Opens with ₹25,00,000 at 8.5% for 20 years.
  - Car loan: ₹1,00,000 to ₹50,00,000; 5% to 20%; 1 to 7 years. Opens with ₹8,00,000 at 9.5% for 5 years.
  - Personal loan: ₹50,000 to ₹40,00,000; 8% to 30%; 1 to 5 years. Opens with ₹5,00,000 at 14% for 3 years.
  - Affordability: monthly instalment ₹1,000 to ₹5,00,000; 5% to 20%; 1 to 30 years. Opens with ₹25,000 at 8.5% for 20 years.
  - A rate has up to 2 decimals. Years and rupees are whole numbers.
- **Results of the three loans:** monthly instalment, total interest, total payment, a pie of principal against interest, and a table year by year. Affordability shows only the loan amount that the instalment pays for.
- **Download:** each of the three loans as a PDF or an Excel file, made in the browser. No file is made while an entry is wrong.
- Every result says that it is an estimate, not a loan offer.
- **Not there:** no sign-in, nothing is saved (a reload brings back the opening values), no sharing and no comparison of loans side by side.

## The data it keeps

None. The entries live only in the page's memory.

## How it is built

- **One web page:** React, TypeScript, Vite and Tailwind, in `frontend/`. One folder per feature in `src/features/`.
- **No server and no database.** Nothing a person types leaves their browser. A feature that would need to keep or send it isn't possible here: say so.
- **Safety headers:** the page may load and send only its own things. No outside fonts, scripts or trackers, and no inline scripts or styles.
- **Test results:** all go to `reports/`.
- **AWS:** a private S3 bucket behind CloudFront, in `infra/` (Terraform). A person starts every release. A change there can change what the product costs, so say so.

## How a new feature is added

1. Make a folder in `src/features/`, and show it from `App.tsx`.
2. Keep the working-out apart from the screen, in plain functions with their own tests.
3. Every field has a label, and every error says what to do, in words and not by colour alone.

Don't add packages. If the feature can't be built without one, say so.

## Where tests go

- A person's way through the page and accessibility: `e2e/`, run by the app's own pipeline on every pull request.
- Acceptance tests: `frontend/src/acceptance/*.test.ts` or `*.test.tsx`.
- Unit tests: `*.test.ts` and `*.test.tsx` next to the code.

The tests need no network. Run them from the app's folder:

```
npm --prefix frontend test
```
