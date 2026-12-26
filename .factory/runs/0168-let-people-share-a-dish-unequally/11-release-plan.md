# Release: people on a dish can have 1 to 20 shares

## In short
The dish sheet gets a number of shares for each ticked person, and the dish list and "Who pays what" follow those numbers. The risk is low: only the page's files change, with nothing new on AWS, and saved bills are not converted. You can go back by releasing the earlier commit, but the old page then splits every dish equally without saying so.

## What people notice
- Bill keepers: a "Shares for <name>" field for each ticked person, starting at 1, and "Asha ×2, Ravi ×1" in the dish list where numbers differ. Saved bills look and add up as before.
- Bill keepers with the page open during the release: that tab stays the old page until reloaded. It splits equally, and changing a dish there removes that dish's numbers.
- Whoever releases and tests: one staging release, a check on two phones, a UAT sign-off, then production.

## Before
- [ ] **Not done yet** (developer): add the browser test under `before_release` in the run's `08-tasks.yaml` to the end of `e2e/journey.spec.ts` and get it onto `main`. Those lines have never been run. If the test fails, don't release.
- [ ] (Releaser) Pick the full 40-character commit on `main` that has both changes and that test, with the `tests` check green. Call it NEW and use it in every step.
- [ ] (Releaser) Find out what runs now: in Actions, Release, the newest successful run "Release … to production". Call its commit OLD and write it down. I couldn't see whether the app is running anywhere. If there is no such run, this is the first production release: set up what is missing as in `infra/README.md`, "Set it up", take the commit on `main` from before these two changes as OLD, skip step 6, and in step 9 just enter the bill from step 2 and do the change from step 4.
- [ ] (Releaser) Check OLD's marks, so that you can go back to it: `gh api "repos/OWNER/NAME/commits/OLD/statuses?per_page=100" -q '.[] | .context + " " + .state'`. The newest `staging` line must say `success`, and so must the newest `uat` line unless `SKIP_UAT` is `true` for production. If not, do step 1 and then run Actions, UAT sign-off for OLD after trying it.

## Steps
1. Put OLD on staging, if it isn't the newest successful staging release: Actions, Release, Run workflow from `main`, `environment` = `staging`, `version` = OLD. The run is green.
2. On an iPhone and an Android phone, open the staging address and enter a made-up bill: Asha and Ravi, one dish "Paneer" of ₹300 for both, tax 10, tip 5. Each pays ₹172.50. Close nothing and clear nothing.
3. Release NEW to staging: the same workflow, `environment` = `staging`, `version` = NEW. The run is green, including "Scan staging for weak points" (unless `SKIP_SCAN` is `true`).
4. Reload the page on both phones. The bill and both amounts are unchanged, with no message about unreadable data. Change "Paneer": both have 1. Give Asha 2 and save. The list shows "Asha ×2, Ravi ×1", Asha pays ₹230.00, Ravi ₹115.00, total ₹345.00. Reload: the same.
5. **Not done yet** (REQ-1.e, REQ-5.d): on staging, by hand on both phones at 360 px wide. First tap "Clear", because Asha and Ravi from step 2 are still there and a bill holds only 20 people. Add 20 people with different names of 30 characters, "Testperson 01 Abcdefghijklmnop" to "Testperson 20 Abcdefghijklmnop". Add a dish, tick all 20 and give one of them 2, leaving the others at 1. On the dish sheet there is no sideways scrolling, every name and number can be read and changed, and "Save dish" and "Cancel" can be reached, also with the on-screen keyboard open. Tap "Save dish". The dish list shows all 20 names, each with its ×number (one ×2, nineteen ×1), with no sideways scrolling and no cut-off text. The page looks right under the CloudFront policy (styled, nothing overlapping). If a phone is not 360 px wide, do this step also in a desktop browser's device view set to 360 px.
6. On a phone, open the production address while it still runs OLD, enter the bill from step 2 and leave it.
7. Record the result: Actions, UAT sign-off, Run workflow, `version` = NEW, `result` = `passed` (or `failed`, and stop here), `notes` = what was tried.
8. Release to production: Actions, Release, Run workflow from `main`, `environment` = `production`, `version` = NEW. The run is green, including "Check that the product answers".
9. Reload the production page on the phone from step 6: ₹172.50 each, as before. Then do the change from step 4: ₹230.00 and ₹115.00.

## Database
No change: there is no database. Each browser keeps its own bill, and nothing is converted. A dish gets a new field, `shares`, only when somebody saves a number other than 1. The old page ignores that field and can still open the bill.

## Servers
No change

## Watch
There are no logs from the page, so watch by trying it (step 9, and once more the next day) and through what people report.

| What | Normal | Go back when |
| --- | --- | --- |
| A bill saved before the release, unchanged since, after a reload | Same people, dishes and amounts, to the paisa | Any of them differs |
| "Could not be read" message | Not shown for a bill that opened before | It appears for such a bill |
| "Something went wrong on this page" | Never | It appears and you can repeat it |
| The bill from step 4 | ₹230.00 + ₹115.00 = ₹345.00 | Other amounts in a reloaded tab |
| Dish sheet on a phone | "Save dish" and "Cancel" can be reached | They can't, so a dish can't be saved or left |

Different amounts in a tab that has not been reloaded since the release are expected. Reload before judging.

## Undo
1. Actions, Release, Run workflow from `main`, `environment` = `production`, `version` = OLD. It takes one Release run, which is stopped after 40 minutes at the latest.
2. Reload the page and check that the bill from step 2 opens. Do the same release with `environment` = `staging` if staging should match.
3. What is lost: nothing is erased by going back, but the old page shows equal amounts, also for dishes with different numbers, without saying so. Tell anyone who used shares. The numbers count again when NEW returns, except on dishes changed in between.

## Afterwards
- When NEW returns after going back, or on the day after the release, ask testers with old tabs to reload them and check the numbers on dishes they changed there.
- Clear the made-up test bills on the phones ("Clear") once you no longer need them for comparison.
