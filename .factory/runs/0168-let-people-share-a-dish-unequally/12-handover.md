# Handover: people on a dish can pay unequal shares

## For users
- When you add or change a dish, each ticked person now has a number of shares next to their name. It starts at 1.
- Give someone who ate more a higher number, from 1 to 20. With Asha at 2 and Ravi at 1, Asha pays two thirds of that dish and Ravi one third.
- Leave everyone at 1 and the dish is split equally, as before.
- When the numbers on a dish differ, the dish list shows them, such as "Asha ×2, Ravi ×1", for every person on the dish, even when there are more than six.
- Each dish has its own numbers. Tax and tip still follow what each person ate.
- To leave someone out of a dish, untick them. If you tick them again, they are back at 1.
- Bills you had already saved open as before, with the same amounts.
- If the page was already open when the new version came out, reload it before you use shares.

## How to show it
Use made-up names. Start with an empty bill ("Clear", then "Yes, clear the bill"). This erases whatever bill is on that phone.

1. Under "Friend's name", add Asha and then Ravi with "Add person".
2. Tap "Add dish". Enter "Paneer" and price 300, and tick Asha and Ravi. Each gets a field showing 1. Tap "Save dish". Each pays ₹150.00.
3. Under "Tax and tip", enter tax 10 and tip 5. Each pays ₹172.50.
4. Tap the pencil next to Paneer, change Asha's number to 2 and tap "Save dish". The list shows "Asha ×2, Ravi ×1".
5. Under "Who pays what": Asha ₹230.00, Ravi ₹115.00, total ₹345.00.
6. Open Paneer again, type 21 for Asha and tap "Save dish". The sheet stays open and says "Shares must be a whole number from 1 to 20." Tap "Cancel". Nothing has changed.
7. Reload the page. The numbers and amounts are still there.

## How to run it
No new settings, jobs, services or commands, and nothing to convert. Only the page's files change.

- Saved bills stay in each phone's browser. A dish now also keeps the numbers of shares that are not 1.
- To release, check or go back, follow `infra/README.md` and the release plan for this change.
- **Going back** to the earlier version keeps saved bills readable, but the old page splits every dish equally **without saying so**. Tell anyone who used shares. The numbers count again when the new version returns, except on dishes changed in between.

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| Amounts are equal although shares were given, or there are no number fields | The tab still runs the old page, or the earlier version was released again | Reload the page. Do this before changing a dish: saving a dish in the old page removes that dish's numbers |
| "Shares must be a whole number from 1 to 20." | A field is empty, 0, above 20, a decimal or not a number | Correct the marked field. To leave a person out, untick them |
| "The bill had changed in another tab, so your last change was not made. This is the saved bill." | The same bill is open in two tabs | Check the bill shown and make the change again |
| "The saved bill could not be read. This is a new, empty bill." | The saved data in this browser is damaged or breaks a rule | If it appears for a bill that opened before the release, don't enter anything, because the next change overwrites the saved data. Report it |
| "This browser can't save the bill, so it will not be kept after you close the page." | The browser blocks storage | Allow site data, or finish the bill without closing the page |
| "Nobody is ticked for …" and no amounts per person | A dish has no one ticked | Tick someone on that dish, or remove it |

## What is not done
- **Left out on purpose:** half shares or other fractions, 0 shares, splitting by typed amounts or percentages, and a breakdown by dish under "Who pays what".
- **The layout on a narrow phone (360 px wide) has no confirmed check.** This covers the dish screen and the dish list with 20 long names, also with the on-screen keyboard open and under the live site's security settings. It was to be checked by hand on an iPhone and an Android phone. We have no record of the result.
- **The automated browser test for that layout is not in the code.** `e2e/journey.spec.ts` still only opens the first page.
- We also have no record here of the sign-off or of the production release itself. Check the release runs before telling users it is live.
- A tab left open with the old page can't be updated from outside. It has to be reloaded.
- **Older points in documents, left as they were:**
  - `README.md` says the browser check "goes through the built page". It only opens the first page.
  - `infra/README.md` says the list of parts "doesn't list the operating system inside the image". This product has no image.

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | Nothing. It says nothing that this change made untrue |
| `infra/README.md` | Nothing. Hosting and release are unchanged |
