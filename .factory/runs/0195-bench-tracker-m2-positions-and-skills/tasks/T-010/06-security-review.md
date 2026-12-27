# Security review: T-010, download the positions as CSV

## In short
The change is safe to take in: the new call has the same roles as the list, takes the company from the sign-in, uses the list's filter and writes only through `CsvDownload`. I found no High or Medium threat, and the two points below are Low. This comes from reading the code; I ran nothing and opened no file in a spreadsheet.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | `GET /api/positions/csv` is named for admin, recruiter and delivery manager | None: a Member is refused, and other calls under `/api/positions/**` stay refused |
| `backend/src/main/java/com/wissen/product/position/PositionController.java` | The new call that builds `positions.csv` | 1 |
| `backend/src/main/java/com/wissen/product/position/PositionService.java` | Reads every matching position of the company | 2 |
| `frontend/src/features/positions/PositionsDownload.tsx` | A button that saves the file, with fixed messages | None: the filters are encoded, and no server text is shown |
| `frontend/src/features/positions/PositionsPage.tsx` | Shows the button | None: the server checks the role |
| `frontend/src/features/positions/view.ts` | Builds the filter part of the address | None: `URLSearchParams` encodes every value |

## Threats

### 1. Low: A spreadsheet that splits at semicolons could run text as a formula
- Where: `backend/src/main/java/com/wissen/product/position/PositionController.java`
- Line: `position.skills().stream().map(Skill::name).collect(Collectors.joining("; ")),`
- Kind: Gain rights
- How: A signed-in user puts a semicolon and then a formula into a text, such as the title `x;=1+1`, or a skill name starting with `=` that lands second in the skills cell. A colleague opens the file in a spreadsheet set to split at `;` instead of `,`, where the quotes around later cells may not hold and the formula may get its own cell. This needs a dishonest colleague and a setting that isn't the usual one in India, and I have not tried it. The weakness for typed semicolons is old, in `CsvDownload`; the joined skills cell follows the requirements and design.
- Fix: None needed now. If staff use such a setting, `CsvDownload` should also put an apostrophe where a formula sign follows a semicolon, for all three files.
- Test: Given a position with the title "x;=1+1", when the file is opened with `;` as the separator, then no cell is calculated.

### 2. Low: The download has no upper size
- Where: `backend/src/main/java/com/wissen/product/position/PositionService.java`
- Line: `return scope.call(company, () -> positions.newest(filter, Integer.MAX_VALUE, 0));`
- Kind: Block the service
- How: The whole file is built in memory, and the ids of all matches go into one query as separate values. PostgreSQL takes at most 65,535 of them, so a company with more positions than that would get an error instead of a file. Only an admin or recruiter can add positions, so reaching this takes a script or many years; 2,000 is what the task asks for and what the Builder's test covers.
- Fix: None needed now. If positions can reach tens of thousands, read them and their skills in blocks.
- Test: Given 70,000 positions, when the list is downloaded, then the file holds them all.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Not part of this change |

## Handled well
- The company comes from who is signed in, and the read runs inside `CompanyScope`, with row level security on the three tables.
- The list and the download share `PositionFilter` and the same filter SQL, so the file can't hold more than the list shows.
- `CsvDownload` stays the only writer of CSV: it quotes every cell and defuses formulas at the start of a cell.
- Any call under `/api/positions/**` that isn't named is refused.
