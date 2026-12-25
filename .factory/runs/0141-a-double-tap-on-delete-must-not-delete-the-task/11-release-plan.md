# Release: a double tap on "Delete" no longer deletes the task

## In short
The delete question now ignores "Delete task" for half a second after it opens, and ignores the second click of a double click. The risk is low: only the page's code changes, not saved tasks or servers. You can go back by releasing the earlier commit, which brings the bug back.

## What people notice
- People who use the list: a double tap or double click on "Delete" leaves the question open. A press on "Delete task" in the first half second does nothing and shows no message, also by keyboard; pressing again works.
- People with the page already open: they keep the old behaviour, including the bug, until they reload.

## Before
- [ ] Release owner: the change is on `main` in GitHub and the check `tests` has passed for that commit. Copy its full 40-character SHA (called NEW below).
- [ ] Release owner: find out whether the page already runs, under Actions, `Release`. If it does, note the full SHA of the last successful run for staging and for production (called OLD below).
- [ ] Release owner, only if it has never run on AWS: do "Set it up" in `infra/README.md` for staging and production. It creates AWS resources and can cost money, so read "What it costs" there first. There is then no OLD.
- [ ] A tester: have a real phone that is 360 px wide, or the nearest you have, for step 2. Not done yet: nothing was tried on a real phone or browser.

## Steps
1. GitHub: Actions, `Release`, `Run workflow`, branch `main`, environment `staging`, version NEW. It worked when the run is green, including "Check that the product answers" and "Scan staging for weak points".
2. On the phone, open the staging address (reload if it was open). Add a test task. Double tap its "Delete" fast, 10 times, pressing "Cancel" after each: the question stays open and the task stays, all 10 times. Then tap "Delete", wait 2 seconds, tap "Delete task": the task is gone, also after a reload. Do the same with a double click on a computer.
3. GitHub: Actions, `UAT sign-off`, `Run workflow`, version NEW, result `passed` or `failed`, and one line on what was tried. Stop here if it failed.
4. GitHub: Actions, `Release`, `Run workflow`, branch `main`, environment `production`, version NEW. It worked when the run is green.
5. Reload the production address and repeat step 2 once with a test task of your own.

## Database
No change. Tasks stay in each person's browser, in the same form.

## Servers
No change

## Watch
There is no server that records what people do, so check by hand, and listen for reports.

| What | Normal | Go back when |
| --- | --- | --- |
| Fast double tap or double click on "Delete" | Question stays open, task stays, 10 of 10 | Don't go back, because the old version is worse. Sign `failed` on staging, or report it as a bug if already in production |
| One press on "Delete task", 2 seconds after the question opens | Task is deleted | It is not deleted, even once after a reload |
| Page address after the release | Page loads and earlier tasks are listed | Page doesn't load, or tasks that were there before are missing, after one reload |

## Undo
1. GitHub: Actions, `Release`, `Run workflow`, branch `main`, the environment to undo, version OLD. It is one workflow run; its duration was not measured here (the job stops after 40 minutes at most).
2. Reload the page and check that it loads and lists the tasks. No saved tasks are lost by going back, and tasks deleted on purpose stay deleted. The double tap bug is back.
3. If there is no OLD (first release): the commit before NEW on `main` can be released the same way, if its `tests` check passed. For production it must first go to staging and get a `UAT sign-off`. Otherwise fix forward with a new commit through the steps above.

## Afterwards
- Ask people who had the page open to reload it, if you can reach them.
- Update `code-map.md`, which still says the app has no features of its own.
