# Release: a double tap on "Delete" no longer deletes the task

## In short
The delete question now ignores "Delete task" for half a second after it opens, and ignores the second click of a double click. The risk is low: only the page's code changes, not saved tasks or servers. You can go back by releasing the version that ran before, or by reverting the change; both bring the bug back.

## What people notice
- People who use the list: a double tap or double click on "Delete" leaves the question open. A press on "Delete task" in the first half second does nothing and shows no message, also by keyboard; pressing again works.
- People with the page already open: they keep the old behaviour, including the bug, until they reload.

## Before
- [ ] Release owner: the change is on `main` in GitHub and the check `tests` has passed for that commit. Copy its full 40-character SHA (called NEW below).
- [ ] Release owner: NEW must be the newest commit (head) of `main` when step 1 runs, because GitHub records the run under that head, not under the typed version. Ask everyone to merge nothing until step 4 is done. If `main` has moved before step 1, take the new head as NEW, once its `tests` check has passed.
- [ ] Release owner: find out whether the page already runs, under Actions, `Release`. If it does, find the last successful run for staging and for production and note what each released (OLD, one for each). Don't use the commit shown on the run: it is the head of `main` at that time, and can differ from what was released. Read OLD from the run's artifact name, `parts-<commit>` (kept 90 days). Check the run's environment in its log: open the step "Check that this version may be released" and expand `env`, where `TARGET` is the environment and `VERSION` the released commit. If you can't read OLD, treat it as "no OLD".
- [ ] Release owner, only if it has never run on AWS: do "Set it up" in `infra/README.md` for staging and production. It creates AWS resources and can cost money, so read "What it costs" there first. There is then no OLD.
- [ ] A tester: have a real phone that is 360 px wide, or the nearest you have, for step 2. Not done yet: nothing was tried on a real phone or browser.

## Steps
1. GitHub: Actions, `Release`, `Run workflow`, branch `main`, environment `staging`, version NEW. First check that NEW is still the head of `main`; if not, take the new head as NEW. It worked when the run is green, including "Check that the product answers" and "Scan staging for weak points", and the commit shown on the run is NEW. If it shows another commit, `main` moved: take that head as NEW and run step 1 again, or step 3 fails with "This version isn't on staging" and step 4 is refused.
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
3. If there is no OLD (first release, or it can't be read): don't release an earlier commit, because `UAT sign-off` and production would refuse it. Instead revert this change on `main`, all of its commits including its tests (GitHub's "Revert" button on its pull request, or `git revert <commit>` and push the way you normally merge). Wait for `tests` to pass, then run steps 1 to 5 with the new head of `main` as NEW. In steps 2 and 5, don't expect the double tap to be safe: check that the page lists the earlier tasks and that a test task can be added and deleted. This takes a full release, including the sign-off.

## Afterwards
- Ask people who had the page open to reload it, if you can reach them.
- Update `code-map.md`, which still says the app has no features of its own.
