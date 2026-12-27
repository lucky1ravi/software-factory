# Lessons: screens in rooms, longer bookings for the manager

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$250.00 | US$12.20 | A small change in an existing app. The plan figure is a ceiling, far above the need. Builder (US$3.55) and Verifier (US$2.57) were the largest parts |
| Working time of the agents | 1440 minutes | 250 minutes | Same. The Builder took 166 of the minutes, over 13 sessions of which 6 came back |
| From the request until now | no limit | 0.2 days | |

## What came back
- **Builder, T-001, T-002, T-003** (and reported at T-004): "a hidden test for REQ-9.b fails". `LocalRunHeldOutTest` reads `README.md`, which the Builder may not change. `07-put-off.yaml` puts it at T-004, and the task list leaves the README to the document update or a person. The logs of T-001 to T-003 show the Builders guessing at a test they could not see and could not satisfy.
- **Builder, T-004, twice:** changed `heldout/BookingRulesHeldOutTest.java`, and the changes were thrown away. The Task Planner had put that hidden test file in the task's files and "done when". A person then had to answer a question about it (`00-answers.md`, 06:19).
- **Builder, T-004:** an earlier feature's test is also called `req_9_b_...`, so "REQ-9.b fails" could mean either of two tests.
- **Builder, T-003:** the tests didn't run on the second machine. The files here don't show why.
- **Test Designer, once:** tests in `BookingRulesHeldOutTest` carried requirement numbers of an earlier run, which were in neither test list.
- **Task Planner, once:** T-002 had `ScreenShownTest.java` but not its checks REQ-4.a and REQ-4.d.
- **Release Engineer and Verifier, one round:** the files here don't show what was wrong.
- **A person, by hand:** removed the two settings from `compose.yaml` and `.env.example` before the first task, and was asked to remove a line in `ci.yml` before the release. This was planned, because the Builder may not change these files.
- **Noticed in build logs T-001 to T-003:** an empty `package.json` above `app/` in the build box made the screen test command end with an error although all tests passed.

## Proposed changes
### 1. No hidden test on a file the Builder can't change
- Where: `skills/test-designer/SKILL.md`
- Change: "Don't write a hidden test that only a change to a file outside the Builder's reach (such as README.md, compose.yaml or the pipeline) can make pass; list that check in the test plan as one for the document update or a person."
- Because: the hidden README test for REQ-9.b sent the Builder back on T-001, T-002 and T-003, where no change it was allowed to make could pass it (`tasks/T-001/09-build-log.md` to `tasks/T-003/09-build-log.md`, `07-held-out.md`).

### 2. No hidden test file in a task
- Where: `skills/task-planner/SKILL.md`
- Change: "Never name a held-out test file in a task's files or \"done when\"; if an old held-out test contradicts a new requirement, say which test and why, so that the new version is put in without the Builder."
- Because: T-004 told the Builder to edit `heldout/BookingRulesHeldOutTest.java`; its changes were thrown away twice and a person had to be asked (`08-tasks.yaml`, `12-facts.md`, `00-answers.md`).
