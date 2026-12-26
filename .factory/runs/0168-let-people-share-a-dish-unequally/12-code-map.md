# Bill Splitter

One web page that splits a restaurant bill among friends, in rupees. React, TypeScript, Vite and Tailwind. No server program, database, sign-in or logs. English only. It is a test app with made-up data.

## People
- **Bill keeper:** the person holding the phone. Enters, changes and clears the bill, sets numbers of shares and reads what each person pays. No sign-in and no other roles. Anyone with the address can open the page; each browser has its own bill.

## What it does
There is one screen, with two sheets over it. From 800 px wide the result stands to the right of the entry blocks.

**Header:** the name "Bill Splitter" (also the tab title) and "Clear".

**People** ("x of 20"): add a friend by name ("Friend's name", "Add person"); rename in the row ("Save name", "Cancel"); remove at once. Removing also unticks the person from every dish and drops their numbers of shares.

**Dishes** ("x of 100"): "Add dish" opens a sheet with dish name, price (₹) and, under "Who shared it", one row per person: a button to tick them and, while ticked, a number of shares (field "Shares for <name>", heading "Shares (1 to 20)"). "Save dish" or "Cancel" (also Escape). The rows scroll; messages and both buttons stay below them.

Each dish row shows name, sharers, price, change and remove. Removal is at once. Sharers:
- "Nobody ticked";
- if the numbers differ: every sharer as "Asha ×2, Ravi ×1", in the order of the people, however many. A list over 40 characters takes the full row below name and price, with the buttons under it;
- if all numbers are equal: names only, or "All N people" when everyone of more than 6 shared it.

**Tax and tip:** two percent fields. The result follows a valid entry while typing; it is accepted or refused on leaving the field, Enter, or leaving or hiding the page.

**Who pays what:** what each person pays (no separate button), then Food, Tax, Tip and Total. No numbers of shares or breakdown by dish. Without people or dishes it says what to add. While any dish has nobody ticked, it names those dishes and shows no amounts per person; the totals still show.

**Clear sheet:** "Clear the bill?" with "Cancel" and "Yes, clear the bill". Erases names, dishes, shares, tax and tip for good, then says "The bill is cleared."

**Footer:** says the bill stays on the phone until cleared (left out while it can't be saved) and that the open page works without internet.

## Rules it keeps
- Up to 20 people; names 1 to 30 characters (Unicode code points), spaces at the ends ignored, unique ignoring capitals.
- Up to 100 dishes; names 1 to 40 characters, may repeat. Price ₹0.01 to ₹1,00,000, at most 2 decimals, no commas. At least one person ticked to save. A refused change keeps the earlier dish.
- Shares are whole numbers 1 to 20, per person and dish. A tick always sets 1, so unticking and ticking again resets it. Spaces at the ends are ignored and "02" counts as 2; empty, 0, 21, decimals, signs and letters are refused ("Shares must be a whole number from 1 to 20."). The text is not corrected and the sheet stays open.
- Tax and tip 0 to 100%, at most 2 decimals, start at 0; an emptied field counts as 0; a refused entry keeps the earlier percent.
- A person bears price × their number ÷ the sum of the numbers of those ticked, on each dish. Parts of single dishes are not rounded.
- Tax and tip are each a percent of the food total, each rounded to a paisa (half up). Each person bears them in proportion to their food.
- Grand total = food + tax + tip. Each person's amount is rounded down; leftover paise go one each to the largest remainders, ties to the person added first. A person with no dish pays ₹0.00.
- All sums use whole paise and hundredths of a percent. Amounts per person use BigInt over the least common multiple of the dishes' sums of numbers. Amounts show ₹, 2 decimals, Indian grouping.
- A "Remove" tap within 300 ms of a removal in the same list is ignored.
- Every change first compares the saved text with what this tab last saw. If another tab saved or cleared, the newer (or empty) bill is shown, the change is dropped and the page says so. A tab does not update by itself before that.
- Nothing typed is sent anywhere. The page makes no network calls of its own, and nothing from the bill goes into the address.

## Data
One entry, `bill-splitter.bill`, in the browser's local storage:
`{ people: [{id, name}], dishes: [{name, price (paise), who: [ids], shares?: {id: number}}], tax, tip (hundredths of a percent) }`.
- `who` alone says who shares a dish. `shares` holds only numbers other than 1 and is left out when there are none. A ticked person without one has 1.
- On reading, `shares` must be missing or a plain object of whole numbers 1 to 20. A number for an id not in `who` is ignored.
- Saved after each accepted change; removed by "Clear". Opening writes nothing.
- Checked against all the rules when read. Unreadable data gives an empty bill and a message; it is overwritten by the next change.
- If reading or saving is refused, the page says the bill will not be kept and works in memory. If removing is refused, it empties the screen and says the saved bill could not be erased.

## Code
| Where | What |
| --- | --- |
| `frontend/src/features/bill/bill.ts` | Types, limits, entry rules, changes |
| `sums.ts` (same folder) | Text to hundredths and to numbers of shares, totals, amounts per person (`shares()`), rupees |
| `billStore.ts` | The only code that touches local storage; other-tab check |
| `BillPage.tsx` | The page, messages, sheets; rebuilt after a takeover or clear |
| `People.tsx`, `Dishes.tsx`, `DishSheet.tsx`, `Rates.tsx`, `Result.tsx`, `ClearDialog.tsx`, `useRemovePause.ts` | Screen parts |
| `frontend/src/ErrorBoundary.tsx` | "Something went wrong on this page" |
| `frontend/src/index.css` | Colours and controls (green brand) |
| `frontend/src/acceptance/` | Acceptance tests by requirement; `helpers.tsx` uses the screen's labels; `heldout/` has more |
| `e2e/` | Playwright: opens the first page of the built app, with an accessibility check |
| `infra/` | Terraform |
| `.github/workflows/release.yml` | Release by hand |

Tests: `cd frontend && npm ci && npm test && npm run build`; Node 22.

## Running it
- Files in a private S3 bucket behind CloudFront (HTTPS, AWS's own address), one set each for `staging` and `production`. Terraform is run by hand.
- CloudFront policy in `infra/web.tf`: `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'`. Page code must work under it: no inline styles, `data:` addresses, web fonts or outside files.
- Releases run from GitHub Actions through the `staging` and `production` environments without stored AWS keys; the release roles trust the environment name. Production needs a staging release and a UAT sign-off (unless `SKIP_UAT` is `true`). A staging release is scanned with OWASP ZAP.
- A mail goes to `budget_email`, if set, when a month's AWS cost passes US$ 5.

## What it can't do, and known gaps
- No discounts, service charge or other charges; no half shares or 0 shares; no split by typed amounts or percentages; one bill only, no history or undo; no sharing or export; no opening without internet; no other language.
- A tab still running a version without shares splits every dish equally, and saving a dish there removes that dish's numbers. The same version released again keeps the numbers stored but shows equal amounts.
- A browser may delete the saved bill (private window, site data cleared, Safari after about 7 days without a visit; not tested).
- Two tabs saving within the same few milliseconds are not handled.
- `frontend/vite.config.ts` sets no preview security header, so `e2e` does not test under the CloudFront policy.
- Playwright uses Chromium only and tests no bill entry. The only speed test times the amounts of the largest bill (under 100 ms). The layout at 360 px has no automated test.
- A refused tax or tip message stays after other changes. With storage reading refused, "Clear" says the saved bill could not be erased even if there was none.
