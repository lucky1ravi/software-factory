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
| `features/positions/SkillPicker.tsx` | Pick, remove and add skills. Enter adds and doesn't save. A skill list still loading is dropped and loaded anew after an add |
| `features/positions/PositionPage.tsx`, `words.ts` | One position, "Position saved", "Position not found" |
| `features/skills/problem.ts`, `AddSkill.tsx` | The error wording moved, so both screens share it |
| `App.tsx`, `api/types.ts` | Two addresses with role checks, the `Position` type |
| `e2e/tour-data.mjs` | Made-up skills and positions (one with the longest values and 10 skills); photographs the form and that position |

## How it was tested
- Front end: 25 files, 84 tests pass, including both REQ-14 acceptance tests (REQ-14.a, REQ-14.b). The build and type check pass.
- New: `AddPositionPage.test.tsx`, 9 tests (save, today asked again, Enter, refusal with an 11th skill, lost connection, `POSITION_ADDED`, delivery manager, not found, and REQ-14.c with a slow skill list).
- Back end (unchanged): all tests pass.
- Two workarounds were needed in the closed box, neither changes the app. Mockito's agent was loaded at start-up (`JAVA_TOOL_OPTIONS=-javaagent:…byte-buddy-agent`), or 14 tests can't start. The front-end tests were run on a copy outside the work folder, because an empty `package.json` there makes the command exit with 1.
- Not checked: the tour and the 360 px width were not run in a browser.

## Came back: a refused Save seemed to do nothing
On a phone, the reasons above the form were off screen. Every refused or failed Save now scrolls to the top, as in the prototype (`onError` in `AddPositionPage.tsx`). The refusal test in `AddPositionPage.test.tsx` checks it, for a second refusal too. All front-end tests (84, on a copy), the build and the back-end tests pass. The test sees the call to scroll, not the screen: it was not tried in a browser.

## The hidden REQ-14.c test
It came back failing. I can't see it.
- Found and fixed: if the skill list was still loading when a skill was added, the Skills screen could show the old list without it. The new test fails without the fix.
- Adding a skill and going to Skills (top bar, address, or opening the app again) already worked.
- My guess at what the test waits for: T-005. "Cancel" now ends on the home page, which has two "Skills" links (top bar and tile), so a test that presses Cancel and then looks for one "Skills" link fails. With the Positions list from T-005, Cancel ends on a screen with one.

## Risk
Low. Nothing on screen links to the form yet: the "Positions" link and list come with T-005, and until then "Cancel" leads to the home page. "Back to positions" and "Edit" are not there yet either (T-005, T-008).

## What I noticed
The prototype also goes to the top on every change of screen. The app doesn't, so "Position saved" may start partly scrolled. Not tried, and left as it is.

From the code, not tried: adding on the Skills screen itself (`AddSkill.tsx`) while its list is still loading may show the old list in the same way. I left it, as it is not this task.

`NotAllowed.tsx` says "Only the admin can see user management, the change log and their downloads". A delivery manager who opens the new-position address now reads that too, under the right heading. I left the shared text as it is.
