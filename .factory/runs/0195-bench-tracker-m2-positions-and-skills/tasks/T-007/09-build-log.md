# The positions list can be filtered by location (T-007)

## Why
The list filtered by status and skill only. There was no address for the locations in use: `/api/positions/locations` was read as a position id and answered 400.

## Plan
1. Add `GET /api/positions/locations` for the three roles.
2. Add `location` to the list filter, compared by the stored key made in Java.
3. Add a "Location" choice beside Status and Skill.

## What changed
| File | Change |
| --- | --- |
| `PositionRepository`, `PositionService`, `PositionController` | Each location in use once, spelled as on the position added first; the list takes `location` |
| `PositionFilter` | Cleans the sent location and makes its key; refuses invisible characters with 400 |
| `SecurityConfig` | Names the new call for admin, recruiter and delivery manager |
| `PositionFilters.tsx`, `view.ts`, `PositionsPage.tsx` | Location choice, combined with the other filters; says when locations could not load |
| `PositionListTest` | New test: capitals and spaces (also Ü), with a status filter, invisible character |

## How it was tested
- All server tests pass (exit 0), and all 105 screen tests pass. The type check passes.
- In the closed box, 14 older tests in three classes first failed because Mockito could not attach to Java. I passed the Byte Buddy agent already in the Maven cache through `JAVA_TOOL_OPTIONS` for that run. No file was changed for it.
- Not run: the browser tests (Playwright), so the three filters were not looked at on a 360 px screen.

## Risk
Low. No database change. A location chosen before its spelling changed can show twice in the choice until another is picked; both filter the same.

## What I noticed
Nothing.
