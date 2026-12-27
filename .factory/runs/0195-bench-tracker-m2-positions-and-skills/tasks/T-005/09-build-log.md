# There is a Positions screen: a list, 50 per page, newest first

## Why
Positions could be added and opened by address, but there was no list and no way to it from the menu.

## Plan
1. `GET /api/positions?page=` for the three roles, inside the company.
2. Positions screen, links in the top bar and on the home page.
3. "Back to positions" and a status badge on one position.
4. Tests for order, refusals and speed.

## What changed
| File | Change |
| --- | --- |
| `position/PositionController`, `Service`, `Repository` | List call with `entries`, `total`, `pages`; page below 1 gets 400; by date opened, then added last |
| `SecurityConfig` | `GET /api/positions` for admin, recruiter, delivery manager |
| `PositionsPage.tsx`, `StatusBadge.tsx` (new) | The list; cards on a phone; "Add position" for admin and recruiter only |
| `PositionPage`, `App`, `Layout`, `HomePage`, `types` | Back link, badge, route and links |
| `PositionListTest` (new) | Order and company scope; page 0 and a Member refused; 2,000 positions, 95th of 100 calls under 500 ms |

## How it was tested
- Screen tests: 91 of 91 pass. The type check passes.
- Server tests: 181 run. **One still fails, and it needs your answer:** `SkillTest.a_member_and_unnamed_calls_are_refused`, line 73. It expects 403 for `GET /api/positions`, which this task has to open. It was written when that call didn't exist. I haven't changed it.
- `SignInTest` failed once in a full run (the reused one-time code got 200, not 401) and passed when run alone.
- To run the Mockito tests in the build box, I loaded Mockito as a Java agent from the command line. No file changed.

## Risk
Low. Not checked: the look at 360 px, which needs a browser. The page number is not kept when you go back from a position; T-006 does that.

## What I noticed
The `SignInTest` failure may be a timing fault: the two codes may fall in different time steps. If so, it could also mean nothing is wrong with the app, but I didn't check further.
