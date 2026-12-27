# Recruiters and admins can fill in a new position on screen (T-004)

## Why
The server could add and open positions (T-003), but no screen could.

## Plan
1. Add `#/positions/add` with the form and a skill picker that can add a missing skill.
2. Add `#/positions/:id` to show the saved position.
3. Guard both by role, add tour data and unit tests.

## What changed
| File | Change |
| --- | --- |
| `features/positions/AddPositionPage.tsx` | The form: one id per form, today asked from the server, all refusals listed, link on `POSITION_ADDED` |
| `features/positions/SkillPicker.tsx` | Pick, remove and add skills. Enter adds and doesn't save |
| `features/positions/PositionPage.tsx`, `words.ts` | One position, "Position saved", "Position not found" |
| `features/skills/problem.ts`, `AddSkill.tsx` | The error wording moved, so both screens share it |
| `App.tsx`, `api/types.ts` | Two addresses with role checks, the `Position` type |
| `e2e/tour-data.mjs` | Made-up skills and positions (one with the longest values and 10 skills); photographs the form and that position |

## How it was tested
- Front end: 25 files, 83 tests pass, including both REQ-14 tests (REQ-14.a, REQ-14.b). The build and type check pass.
- New: `AddPositionPage.test.tsx`, 8 tests (save, today asked again, Enter, refusal with an 11th skill, lost connection, `POSITION_ADDED`, delivery manager, not found).
- Back end (unchanged): 170 tests, no errors.
- Two workarounds were needed in the closed box, neither changes the app. Mockito's agent was loaded at start-up (`JAVA_TOOL_OPTIONS=-javaagent:…byte-buddy-agent`), or 14 tests can't start. The front-end tests were run on a copy outside the work folder, because an empty `package.json` there makes the command exit with 1.
- Not checked: REQ-14.c has no test of its own here (the skill is saved to the shared list at once); the tour and the 360 px width were not run in a browser.

## Risk
Low. Nothing on screen links to the form yet: the "Positions" link and list come with T-005, and until then "Cancel" leads to the home page. "Back to positions" and "Edit" are not there yet either (T-005, T-008).

## What I noticed
`NotAllowed.tsx` says "Only the admin can see user management, the change log and their downloads". A delivery manager who opens the new-position address now reads that too, under the right heading. I left the shared text as it is.
