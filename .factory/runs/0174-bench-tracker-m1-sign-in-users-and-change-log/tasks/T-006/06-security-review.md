# Security review: Filter and download the change log (T-006)

## In short
The change is safe to take on: both change log calls are for admins only, read one company's rows, and pass every filter value to the database as a parameter. There is no High or Medium threat; one Low point concerns CSV files opened in a spreadsheet that splits at semicolons. This is from reading the code; nothing was run here.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/history/History.java` | Filters by date, person and kind; a new query that returns every matching entry | None: values are parameters, and both queries run inside the company's scope |
| `backend/src/main/java/com/wissen/product/history/HistoryController.java` | Filter input is checked; a new call, `GET /api/history/csv` | None: `/api/history/**` is admin only in `SecurityConfig` |
| `backend/src/main/java/com/wissen/product/web/CsvDownload.java` | New: writes CSV, quotes every cell and defuses formulas | 1 |
| `frontend/src/api/client.ts` | Saves a file from the server; a 401 signs out as for other calls | None: the file name is fixed in the code |
| `frontend/src/features/history/HistoryPage.tsx` | Sends the filters and starts the download | None: values are encoded into the address, and the server checks them again |
| `frontend/src/features/history/LogFilters.tsx` | New: filter form that lists the team for "Changed by" | None: the list comes from the admin-only `/api/team`, and names are shown as plain text |

## Threats

### 1. Low: A semicolon in a name can start a new cell in some spreadsheets
- Where: `backend/src/main/java/com/wissen/product/web/CsvDownload.java`
- Line: `return '"' + safe.replace("\"", "\"\"") + '"';`
- Kind: Change data
- How: An admin gives a user a name such as `x;=1+1`. Another admin downloads the log and opens it in a spreadsheet whose list separator is a semicolon, which may split the line there and read the rest as a formula. It needs a hostile admin and such a setting, and was not tried here.
- Fix: None needed now. Before names come from people other than admins, also put the apostrophe after every semicolon that is followed by a formula character, or check the file in such a spreadsheet.
- Test: Given a name `x;=1+1`, when the CSV is opened with a semicolon as separator, then nothing is calculated.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change (no fix was agreed) |
| 2 | Not part of this change (no fix was agreed) |
| 3 | Already in the code and kept by this change: `asWho()` in `Account.java` stores name and email, `checkName` in `TeamService.java` refuses "System", and the screen query and the CSV both read `who_name` |
| 4 | Not part of this change (setup is T-009) |
| 5 | Not part of this change (the code step of sign-in) |

## Handled well
- `CompanyScope` wraps both the page and the CSV query, so the database shows only the admin's own company.
- `ActiveAccountFilter` checks on every call that the account is still active and has the same role, so a removed admin can't keep downloading.
- Filter values reach SQL only as named parameters; the person, the dates and the page number are checked first.
- `CsvDownload` is the one place that writes CSV: every cell is quoted, and formula starts are defused, also after spaces.
