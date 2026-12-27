# Security review: T-004, the form for a new position

## In short
I found no security hole in this change. It adds two screens that use calls the server already guards by role and company, and typed text is shown only as plain text. I read the code and ran nothing.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/App.tsx` | Two new screens, each shown only to the roles that the server also allows | None: `SecurityConfig` checks every call |
| `frontend/src/api/types.ts` | The shape of a position | None: types only |
| `frontend/src/features/positions/AddPositionPage.tsx` | Sends a new position and shows what was refused | None: the server checks every value and takes the company from the sign-in |
| `frontend/src/features/positions/PositionPage.tsx` | Shows one position, with the id taken from the address | None: the id is encoded, and another company's position gives 404 |
| `frontend/src/features/positions/SkillPicker.tsx` | Lists skills and adds one to the shared list | None: same calls and rights as the Skills screen |
| `frontend/src/features/positions/words.ts` | Words for statuses and dates | None: no data is read or sent |
| `frontend/src/features/skills/AddSkill.tsx` | Its error wording moves to a shared file | None: same messages as before |
| `frontend/src/features/skills/problem.ts` | The moved error wording | None: shows the server's answer as plain text |
| `e2e/tour-data.mjs` | Made-up skills and positions for the screen pictures, added through the app's own API | None: no real people or data |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | `if (skills.count() >= MOST_SKILLS)` in `SkillService.java`, which the form's "Add skill" goes through; not changed here |
| 2 | `new History.Subject("Position", position.id(), ...)` in `PositionService.java`; not changed here |
| 3 | `CleanText.of` refuses format characters and normalises to NFC, used by `SkillService.java`; renaming a skill is not part of this change |
| 4 | `MOST_IDS_READ = 100` in `PositionRules.java`, applied before database work in `PositionService.add`; editing a position is not part of this change |

## Handled well
- The new screens don't replace any server check: `SecurityConfig` names each call with its roles and refuses the rest under `/api/positions/**` and `/api/skills/**`.
- Every change sent by the form goes through `post`, which carries the anti-forgery token.
- Names and titles are shown as React text, never as HTML.
- Signing out still clears the loaded skills and positions.
