# Lessons: To-do list (run 0122)

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$250.00 | US$15.04 | The limit was far above the use. The facts give no further cause |
| Working time of the agents | 1440 minutes | 130 minutes | As above. The Builder took the most (54 minutes, 17 sessions) |
| From the request until now | no limit | 0.3 days | |

## What came back
- Security Reviewer, T-001 and T-006: "Threat 1 isn't in the table under '## Changed files'". The old, unfixed header in `app/infra/web.tf` was reported as a threat, but the unchanged file was not in the table. The final T-001 review lists it as "Not changed by this task".
- Builder, T-003: a hidden test for REQ-8.a failed. A real fault was found and fixed (a year with a leading zero sorted wrong). The Builder could not confirm that this was what the test checked.
- Builder, T-004, twice: hidden tests for REQ-7.d and REQ-8.a failed although the Builder found no fault. Both use the Open view (`heldout/req-07-past-due-edges`, `heldout/req-08-order-added`), which T-005 builds. A person had to answer. `07-put-off.yaml` now moves them to T-005.
- Builder, T-005: the hidden test for REQ-6.a deletes a task (`heldout/req-06-open-count-follows`), which T-006 builds. It is now moved to T-006.
- Release Engineer: the "Undo" plan needed a person's correction. It could not work by releasing the placeholder, which never passed staging and UAT (`comments/again-1.md`).
- The person was asked three times about the same `infra/` and GitHub steps (`00-answers.md`, 02:05, 04:01 and 04:16) and gave the same kind of answer each time. The steps are still not done.
- Also seen: the Builder could see the hidden tests in `app/frontend/src/acceptance/heldout/` (`tasks/T-003/09-build-log.md`). It says it did not open or run them.

## Proposed changes
### 1. A hidden test names what else it needs
- Where: `skills/test-designer/SKILL.md`
- Change: "If a hidden test uses a control that belongs to another requirement, such as a view or deleting, name that requirement with the test, so that it runs only once both are built."
- Because: three hidden tests ran before the views or deleting existed, which sent T-004 and T-005 back and needed a person's answer (`07-put-off.yaml`, `tasks/T-004/09-build-log.md`, `tasks/T-005/09-build-log.md`).

### 2. Check that the way back can pass the release gates
- Where: `skills/release-engineer/SKILL.md`
- Change: "Before writing 'Undo', read the release workflow and make sure the version you go back to passes every gate; a commit that never passed staging and UAT, as before a first release, needs a revert released as a new commit."
- Because: the first plan went back by releasing the placeholder, which the pipeline stops (`comments/again-1.md`).

### 3. Ask once about a step left to a person
- Where: `skills/builder/SKILL.md`
- Change: "When `00-answers.md` or the task list already leaves a step to a person before release, don't ask about it again: list it as not done in your build log and hand over."
- Because: the same four steps were put to the person again at T-008, after being settled before the first task (`00-answers.md`, `tasks/T-008/09-build-log.md`).
