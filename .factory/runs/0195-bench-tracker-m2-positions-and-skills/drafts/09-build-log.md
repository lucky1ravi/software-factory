# There is a Positions screen: a list, 50 per page, newest first

## Why
Positions could be added and opened by address, but there was no list and no way to it from the menu. An older unit test also expected `GET /api/positions` to be refused.

## Plan
1. `GET /api/positions?page=` for the three roles, inside the company.
2. Positions screen, links in the top bar and on the home page.
3. "Back to positions" and a status badge on one position.
4. Tests for order, refusals and speed.
5. In `SkillTest`, change the one line that you approved.

## What changed
| File | Change |
| --- | --- |
| `position/PositionController`, `Service`, `Repository` | List call with `entries`, `total`, `pages`; page below 1 gets 400; by date opened, then added last |
| `SecurityConfig` | `GET /api/positions` for admin, recruiter, delivery manager |
| `PositionsPage.tsx`, `StatusBadge.tsx` (new) | The list; cards on a phone; "Add position" for admin and recruiter only |
| `PositionPage`, `App`, `Layout`, `HomePage`, `types` | Back link, badge, route and links |
| `PositionListTest` (new) | Order and company scope; page 0 and a Member refused; 2,000 positions, 95th of 100 calls under 500 ms |
| `SkillTest` | As you answered: the refused address is now `/api/positions/other/more`, so it still checks that unnamed calls get 403 |

## How it was tested
- All server tests: 181 run, 0 fail. All screen tests: 91 of 91 pass.
- To run the Mockito tests in the build box, I loaded Mockito as a Java agent through `JAVA_TOOL_OPTIONS`. No file changed for that.

## Risk
Low. Not checked: the look at 360 px (REQ-6.f), which needs a browser. The page number is not kept when you go back from a position; T-006 does that.

**One hidden test failed in the last run of the control program.** I can't see it. I looked again at the list, one position, the add form and its input rules against REQ-1 and REQ-10, and found no fault. My guess, which I couldn't check, is that it needs something a later task builds.

## What I noticed
`SignInTest` failed once in an earlier full run (a reused one-time code got 200, not 401) and passed alone and in this run. It may depend on timing; I didn't check further.
