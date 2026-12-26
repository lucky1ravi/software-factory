# The change log can be filtered and downloaded (T-006)

## Why
The admin could only page through the whole log. There was no filter and no CSV file.

## Plan
1. Add a filter (dates, person, kind) to `History` and its page call.
2. Add `CsvDownload` and `GET /api/history/csv`.
3. Add the filter form, messages and download to the change log screen.
4. Add unit tests, then run all tests.

## What changed
| File | Change |
| --- | --- |
| `history/History.java` | Filter for pages; `all()` for the file. Both queries are fixed text with named parameters; a null value leaves its condition open |
| `history/HistoryController.java` | Filter values, `DATES_WRONG`, `change-log.csv` (7 columns, times in UTC) |
| `web/CsvDownload.java` (new) | Quotes every cell, stops formulas, UTF-8 with byte order mark |
| `features/history/LogFilters.tsx` (new), `HistoryPage.tsx` | Filters, Download CSV, messages for no match, wrong dates and failed download |
| `api/client.ts` | `download()`, which saves a file only when all of it has arrived |

A second deactivation already gave 204 and no entry, so `TeamService` did not change.

## How it was tested
- Before the change, 5 of the 6 tests in `Req14`, `Req23` and `Req24` failed.
- Backend: all 89 tests passed with Mockito's agent in `JAVA_TOOL_OPTIONS` (without it, the 5 in `PasswordResetTest` cannot start Mockito in this sandbox).
- Frontend: all 34 tests passed and the type check is clean. The command still ends with exit code 1 here: the sandbox puts an empty `package.json` above `app/`, and Vitest prints an error about it.
- New unit tests: `HistoryTest.aNewKindIsFoundByItsFilterAndItsFileRunsNoFormula` and one in `HistoryPage.test.tsx` (local days, wrong dates, no match, failed download), plus one there that wrong dates hide loaded entries.
- In the older `HistoryPage.test.tsx` test, only the fake server changed: it now also answers `/api/team`, which fills "Changed by". Its checks are the same.
- The two security findings (query built from text) are corrected. The security check itself was not run here.
- Not checked: the screen and the download in a real browser, also at 360 px.

## Corrections after review
- Wrong dates showed the unfiltered log from the cache under the message. They now have their own query key, so only the message shows.
- A year of five digits broke the page. It is now refused with "The dates are wrong: a year has at most four digits.", and the fields have `max="9999-12-31"`.

## Hidden tests for REQ-17.a
I found no fault. A temporary test showed that a changed email and the current sign-in reset both end an open session (401); the acceptance test covers a changed role. The design's `temporary-password` call answers 404: T-008 builds it. I think the two hidden tests wait for that call, but I can't see them.

## Risk
Low to medium. The CSV is built in memory; the planned load test with 100,000 entries (before release) would show if that is too slow.

## What I noticed
Nothing.
