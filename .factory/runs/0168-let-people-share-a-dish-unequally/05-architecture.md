# Design: Unequal shares of a dish

## In short
The dish sheet gets a number field next to each ticked person, and the sums split a dish by those numbers. Everything stays inside the existing web page and in the browser's storage: no server, no new tool, no change on AWS. It adds US$ 0 a month. Bills already saved on phones are not converted: a dish without numbers simply means 1 share each. What could go wrong most easily: a tab that still runs the old page ignores the numbers and shows equal amounts until it is reloaded.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Page | React 19, TypeScript, Vite and Tailwind 4 | Used today |
| Saved bill | The browser's local storage, entry `bill-splitter.bill` | Used today |
| Exact sums | BigInt, built into the browser | Used today |
| Tests | Vitest, Testing Library and Playwright | Used today |
| Hosting and release | S3, CloudFront and the GitHub Actions release | Used today, not changed |

## New in the stack
None

## Parts
All files are in `frontend/src/features/bill/`, unless a path is given.

| Part | Today | After this |
| --- | --- | --- |
| `bill.ts` | A dish has `who`, the list of ticked people | A dish may also have `shares`, the numbers that are not 1 (see `05-data-model.md`). New here: `MAX_SHARES` = 20, a function that gives a person's number on a dish (1 if none is saved), and the check of the typed numbers in `dishProblems`. `removePerson` also drops the person's number from every dish |
| `sums.ts` | Splits a dish by how many people are ticked | Splits it by each person's number out of the sum of the numbers. Also turns the typed text of a number into 1 to 20, or into "not allowed" |
| `billStore.ts` | Checks saved data against all the rules | Also accepts and checks `shares`. The other-tab check stays as it is |
| `DishSheet.tsx` | One button per person, side by side; messages under the fields; the whole sheet scrolls | One row per person: the button, and a number field while the person is ticked. The rows scroll; messages, "Cancel" and "Save dish" stay in view below them |
| `Dishes.tsx` | Shows the sharers' names | Shows "Asha ×2, Ravi ×1" when the numbers on a dish differ |
| `BillPage.tsx`, `Result.tsx`, `People.tsx`, `Rates.tsx`, `ClearDialog.tsx` | | No change |
| `frontend/src/acceptance/helpers.tsx` | Describes the saved bill for the tests | Its dish may also have `shares` |
| `e2e/` | One test: the first page opens | Also tests the sheet and the dish list at 360 px, because only a real browser can check a layout |

The one decision that is hard to change later is the form of the saved numbers: `adr/1-keep-share-numbers-beside-the-ticked-people.md`.

## Main flow
```mermaid
sequenceDiagram
  participant K as Bill keeper
  participant S as Dish sheet
  participant P as Page
  participant B as Browser storage
  K->>S: Tick Asha and Ravi, both start at 1
  K->>S: Type 2 for Asha, tap "Save dish"
  S->>B: Did another tab save since this tab last looked?
  alt Another tab saved
    P-->>K: The newer bill and the message, new numbers dropped
  else A number is not allowed
    S-->>K: Message, the sheet stays open, nothing is saved
  else All is well
    P->>B: Save the whole bill, numbers included
    P-->>K: "Asha ×2, Ravi ×1" and the new amounts
  end
```

**How a dish is split.** A person's part is price × their number ÷ the sum of the numbers of those ticked. The steps after that stay as they are: tax and tip follow the food, every person's amount is rounded down once at the end, and leftover paise go to the largest remainders, ties to the person added first.

Today `sums.ts` uses a fixed number, `UNIT`, that can be divided by 1 to 20. The sum of the numbers can now be up to 400, so `UNIT` no longer works. Instead, `shares()` works out one common multiple for the bill: the least common multiple of the sums of its dishes. It does so once per call, with BigInt.

## API
None

The page makes no calls and answers none. That stays so.

## Easy to get wrong
- **Rounding in between:** never round a person's part of a single dish, and never use decimal numbers for it. Otherwise ties such as REQ-4.c go wrong, or 5 and 5 differ from 1 and 1 (REQ-4.d). Keep whole BigInt sums over the common multiple until the end.
- **The number field must be a text field:** use `inputMode="numeric"`, not `type="number"`, which hides letters from the page. Set no maximum length and don't correct the text: "100" must not turn into "10". Spaces at the ends are ignored. Only the digits 0 to 9 count, and the value must be 1 to 20.
- **`who` decides who shares:** always go through `who` and look up the number. Never go through `shares` to find people. An old tab can leave a number behind for a person it removed. That number must count for nothing and must not make the bill unreadable.
- **Ticking always starts at 1:** a tick sets the text to "1", whatever was there before. Only the numbers of ticked people are checked and saved.
- **Leave `shares` out when every number is 1.** Equal dishes are then saved exactly as today. A dish with 5 and 5 does keep its numbers.
- **Build the dish anew when saving:** the sheet hands over a new dish with the numbers of those ticked now. Old numbers are not merged in.
- **A message out of sight:** "Save dish" now stays in view while the rows scroll. So all messages of the sheet (name, price, nobody ticked, shares) go into the part with the buttons, in this order. Several can show at once, as now. That part may take at most half of the sheet and scrolls if it needs more. Fields with a wrong entry are marked with `aria-invalid`, as now. A tick or untick takes away the messages about people and shares until the next "Save dish".
- **"Save dish" stays inside the form,** so that Enter still saves. Escape still cancels.
- **Order of the checks when saving:** first the other-tab check that exists (`isCurrent`), then the entries. The existing message about another tab stays as it is and covers REQ-1.d.
- **A dish with nobody ticked** has the sum 0. The common multiple must skip it, so that nothing is divided by 0. The page shows no shares then, as now.
- **Names for screen readers and tests:** each field has the label "Shares for <name>". The buttons keep the person's name alone as their name.
- **The CloudFront policy:** no inline styles. Use Tailwind classes, as now. The e2e tests don't run under that policy, so check the page on staging.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Work out the amounts of the largest bill | Under 100 ms for 100 dishes, 20 people and many different sums of numbers | Vitest: time `shares()` on such a bill on the build machine |
| Exact sums | The amounts add up to the grand total in all of 10,000 made-up bills with numbers from 1 to 20 | Extend the existing test in `sums.test.ts` |
| Equal numbers | The same amounts as with 1 each, in all of 1,000 made-up bills | Vitest: give everyone on a dish the same number and compare |
| Bills from before | Every one of 5 bills saved by today's version opens with the same people, dish list, tax, tip and amounts as today. There is no message about unreadable data, and no character of the saved text changes on opening | Vitest: before `sums.ts` changes, store as fixed test data the saved text, dish list and amounts of 5 made-up bills: one dish for two people; tax and tip with leftover paise; a dish that all of 7 people share; a dish with nobody ticked; 20 people with 100 dishes. Then open each text in the new page and compare |
| Dish sheet on a phone | At 360 × 640 px with 20 names of 30 characters: no sideways scrolling, every field can be reached, "Save dish" and "Cancel" are in view | Playwright, with the existing accessibility check on the open sheet |
| Dish list on a phone | At 360 px with the same 20 people and different numbers: no sideways scrolling, nothing cut off | Playwright |

Also try the sheet by hand on an iPhone and an Android phone during UAT. The on-screen keyboard can cover the buttons until it is closed, and no automatic test shows that.

## What I assumed
- One person uses one bill on one phone, with the limits of today: 20 people and 100 dishes.
- The prototype shows what is new, not a new look. These things stay as the app has them today, because the requirements don't change them: the green colours, icon buttons, "Add person", "Add a dish", the place of "Add dish", the existing message texts and the footer.
- From the prototype come: the rows with a 68 px number field, "Shares (1 to 20)" above the fields, the fixed part with the buttons, and the text "Shares must be a whole number from 1 to 20."
- In the dish list, names with different numbers and more than 40 characters in all go across the full row, below the dish name and price, with the two buttons under them. This is as in the prototype. The prototype does the same for long lists with equal numbers. I left that out, because REQ-5 says that those dishes look as they do now.
- "02" counts as 2, as in the prototype. "1.0" and "+2" are refused.
- `code-map.md` and the code agree on everything this design touches. I read the code but ran nothing.

## Not needed now
- A server or a database: nothing has to leave the phone (P9).
- A version number in the saved bill, or a conversion of old bills: a missing `shares` already says "1 each".
- A library for fractions: BigInt does it.
- Plus and minus buttons: the requirements ask for an entry that can be wrong and is then refused, and a field does that.
- A change to `infra/`, the release or the footer.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | A number field per ticked person in `DishSheet.tsx`, saved in the `shares` of that dish only. Typing stays in the sheet until "Save dish", so "Cancel" changes nothing. The existing other-tab check drops the entry, shows the newer bill and says so. The rows wrap long names at 360 px, and the buttons stay in view |
| REQ-2 | A text field keeps what was typed. `dishProblems` refuses anything but 1 to 20, the sheet stays open with the message, and nothing is saved. `billStore.ts` checks the same limits when it reads a bill |
| REQ-3 | Every tick sets the field to "1", and a missing number counts as 1 |
| REQ-4 | `shares()` in `sums.ts` splits by number out of the sum of the numbers, with exact whole sums. Rounding, tax and tip stay as they are. `removePerson` drops only the removed person's number |
| REQ-5 | `Dishes.tsx` compares the numbers of those ticked. If they differ, it shows every name with its number in the order of the people, before the rule for "All N people" applies. If not, it shows what it shows today |
| REQ-6 | Dishes without `shares` are valid and mean 1 each. Opening a bill writes nothing. Changing one dish leaves the others without `shares` |
