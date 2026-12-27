# Security review: T-008, edit a position and change its status

## In short
The change is safe: the server checks the role, the company and the version on every edit, and writes the change and its log entries in one transaction. I found no High or Medium threat, only one Low gap in how the change log compares skill lists. I read the code but ran no tests or app.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | `PUT /api/positions/{id}` is opened to admins and recruiters only | None: other roles and other methods stay refused |
| `backend/src/main/java/com/wissen/product/position/Position.java` | Two helpers that copy a position | None: no way in |
| `backend/src/main/java/com/wissen/product/position/PositionController.java` | The new edit call | None: company and actor come from the sign-in, the id from the address |
| `backend/src/main/java/com/wissen/product/position/PositionRepository.java` | Row lock, update, and removing a position's skill links | None: fixed SQL with parameters, inside the company's scope with row level security |
| `backend/src/main/java/com/wissen/product/position/PositionRules.java` | The sent version is read | None: a missing or old version is refused |
| `backend/src/main/java/com/wissen/product/position/PositionService.java` | Edit with lock, version check, input rules and log entries | 1 |
| `frontend/src/App.tsx` | Edit route and Edit button by role | None: only the screen, the server checks |
| `frontend/src/api/client.ts` | A `put` call | None: sends the anti-forgery token like the other changes |
| `frontend/src/features/positions/AddPositionPage.tsx` | Removed, replaced by `PositionForm.tsx` | None: no protection lost |
| `frontend/src/features/positions/EditPositionPage.tsx` | Loads a position for the form | None: the id is encoded in the call, and the server checks it |
| `frontend/src/features/positions/NotFound.tsx` | Shared "not found" page | None: fixed text |
| `frontend/src/features/positions/PositionForm.tsx` | Form for adding and editing | None: text is shown by React as text, not as HTML |
| `frontend/src/features/positions/PositionPage.tsx` | Edit button | None: shows the same data as before |

## Threats

### 1. Low: A skill name with a semicolon can hide a change of skills from the change log
- Where: `backend/src/main/java/com/wissen/product/position/PositionService.java`
- Line: `.collect(Collectors.joining("; ")));`
- Kind: Deny an action
- How: A recruiter first adds a skill named "AWS; Java", which is itself logged. On a position with the skills "AWS" and "Java", they replace both with that one skill. The old and new texts are equal, so the log gets no "Skills" entry, although the position's skills and version changed and the skill filter no longer finds it under "Java". The harm is small: the position still reads the same.
- Fix: Refuse ";" in a skill name, where the name is checked in `SkillService`.
- Test: Given the add-skill call, when a user sends "AWS; Java", then the answer is 400, and no skill is added.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | `if (skills.count() >= MOST_SKILLS)` in `backend/src/main/java/com/wissen/product/skill/SkillService.java`, there before this change |
| 2 | `new History.Subject("Position", after.id(), ...)` in `PositionService.java`: edit entries hold the position's id |
| 3 | `CleanText.of` refuses `Character.FORMAT` and normalises to NFC; edited code name, title and location go through it too. Renaming a skill is not part of this change |
| 4 | `refuseTooManyIds(sent)` in `PositionService.edit`, before the row is locked; the skills are then read in one query |

## Handled well
- The position is locked before its version is compared, so two saves at once can't both win.
- The edit takes the position's id from the address, not from the body (`sent.withId(id)`).
- Chosen skills are looked up inside the company's scope, and the links include `company_id`.
- An open form keeps the version it opened with.
- The app's database login can delete only skill links, not positions or skills.
