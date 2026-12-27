# The positions list can be filtered by status and skill (T-006)

## Why
The list showed every position. There was no way to narrow it (REQ-7, REQ-8).

## Plan
1. Read `status` and `skill` in `GET /api/positions`; refuse unreadable ones with 400.
2. Use one fixed piece of filter SQL for the list and the count.
3. Add the two choices to the screen; a new filter goes to page 1.
4. Keep filters and page while a position is open; drop them on leaving Positions.

## What changed
| File | Change |
| --- | --- |
| `position/PositionFilter.java` (new) | Checks the two filters and holds them as values |
| `PositionController`, `PositionService`, `PositionRepository` | List and count use the filter |
| `PositionStatus`, `PositionRules` | Reading a status or an id is now shared with the filter |
| `PositionFilters.tsx` (new), `PositionsPage.tsx` | "Status" and "Skill" choices, "No positions match", last page if the page is gone |
| `PositionsArea.tsx`, `view.ts` (new), `App.tsx` | The three position screens share the filters and page, which are dropped on leaving |

## How it was tested
- The task's tests failed before the change (no filtering, no filter fields).
- After the security finding (a query put together from text), the list and the count use one fixed piece of SQL with named parameters. Then all 188 backend tests and all 101 screen tests passed.
- The security check itself was not run here.
- Added: `PositionListTest.both_filters_count_together_and_an_unreadable_one_is_refused` (also REQ-8.c), a speed check of a filtered list with 2,000 positions (under 500 ms), and `PositionsPage.test.tsx` (filters kept and dropped; a page that is gone).
- In this box Mockito could not attach itself, so 14 older and T-003 tests did not start. With Mockito loaded as a Java agent (`JAVA_TOOL_OPTIONS`, no file changed) they pass.
- Not checked: the screen in a real browser, also at 360 px.

## Risk
Low. Filters are kept in memory only: reloading the page clears them. Pressing "Positions" in the top bar while already in Positions keeps them.

## What I noticed
Nothing.
