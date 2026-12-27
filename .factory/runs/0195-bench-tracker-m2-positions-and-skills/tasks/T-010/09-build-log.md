# Positions can be downloaded as CSV (T-010)

## Why
The design has a positions file (REQ-11), but there was no address and no button for it.

## Plan
1. `GET /api/positions/csv` for the three roles, with the list's filter and order, written by `CsvDownload`.
2. A "Download CSV" button on the Positions page that says when it saved or failed.
3. A test that 2,000 positions download in under 3 seconds.

## What changed
| File | Change |
| --- | --- |
| `PositionController.java` | New `/csv` address: six columns, skills joined by "; ", status in words, date as 2026-12-27 |
| `PositionService.java` | `all()`: every match, using the list's own query |
| `SecurityConfig.java` | The new address is named for admin, recruiter and delivery manager. Others are refused |
| `PositionsDownload.tsx` (new), `PositionsPage.tsx` | The button and its messages. A filter change clears the message |
| `view.ts` | The list and the download build their filters in one place |
| `PositionListTest.java` | New test: `a_download_of_2000_positions_holds_them_all_and_comes_in_under_three_seconds` |

## How it was tested
- Before the change, 3 of 4 `M2Req11CsvTest` tests and `[REQ-11.d]` failed (no address, no button).
- All backend tests: 234, no failures. All screen tests: 123 passed, three runs in a row. Type check and build pass.
- This box needed two workarounds, with no file changed: Mockito's agent was loaded at start (`JAVA_TOOL_OPTIONS=-javaagent:…`), and the screen tests ran from a copy of `app/`, because an empty `package.json` of the box above `app/` stops Vitest with an error.
- Not checked: the page in a real browser, including the button at 360 px.

## Risk
Low. It only reads, inside the company's scope, and formulas are made harmless by `CsvDownload`. The file is built in memory, and the database query takes one value per position, so it would fail above about 65,000 matching positions.

## What I noticed
In earlier screen test runs from a copy, a few runs ended with `window is not defined` after all tests had passed, reported for `m2-req1-lost-answer` and `m2-req5-two-editors`. It did not come back in the last three runs. I did not find the cause or whether it happens without this change.
