# The admin can rename a skill (T-009)

## Why
Skills could be added but never corrected. There was no server call and no button to rename one.

## Plan
1. Add `PATCH /api/skills/{id}` for admins: lock, compare `oldName`, clean, check for a clash, write, log once.
2. Add Rename to the Skills screen for admins, with "Load the new name" after an overtaken rename.
3. Run all tests and read the change.

## What changed
| File | Change |
| --- | --- |
| `skill/SkillController`, `SkillService`, `SkillRepository` | The rename call. It takes turns with additions, locks the skill and answers `SKILL_CHANGED`, `SKILL_EXISTS` (409) or 404. The same name again adds no log entry |
| `config/SecurityConfig` | `PATCH /api/skills/{id}` for admins only |
| `features/skills/SkillList.tsx`, `RenameSkill.tsx` (new), `SkillsPage.tsx` | Rename button and form. The old name is kept from when the form opened |
| `App.tsx` | Tells the Skills screen whether the person may rename (not in the task's file list) |
| `skill/SkillTest.java` | New unit test |

## How it was tested
- Screen tests, all: 120 of 120 pass. The TypeScript check passes.
- Server tests, all: 226 ran, 0 failures, 16 errors. All errors are in `ParallelSecondFactorTest`, `PasswordResetTest` and `PositionTest`: the mocking library (Mockito) could not attach itself to Java in this closed box. **These 16 are not checked here.**
- After that run I added `a_rename_is_cleaned_kept_to_the_company_and_logged_only_when_it_changes`. It passes, with the rest of `SkillTest` and the acceptance tests for REQ-5, 15, 16 and 18.
- The change was not compared line by line with a copy of the old code: that command was refused here.

## Risk
Low. A rename changes one row and adds one log entry; positions and their versions are not touched. The look of the rename form at 360 px was not checked in a browser.

## What I noticed
Nothing.
