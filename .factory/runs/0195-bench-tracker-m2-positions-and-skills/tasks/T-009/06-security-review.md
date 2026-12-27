# Security review: Let the admin rename a skill (T-009)

## In short
The change is safe: the server lets only an admin rename, only inside their own company, and the new name is cleaned like a new one. The rename and its log entry are saved in one transaction, and no delete call or delete right is added (P6). I found no threat; I read the code and ran no tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | `PATCH /api/skills/{id}` is opened to admins only; other calls under `/api/skills/**` stay refused | None: the role is checked on the server, before the rule that refuses the rest |
| `backend/src/main/java/com/wissen/product/skill/SkillController.java` | New rename call; company and person come from the sign-in, and only the two names from the body | None: the caller can't choose a company or an owner |
| `backend/src/main/java/com/wissen/product/skill/SkillRepository.java` | Locks and renames one skill, with bound parameters | None: row level security hides other companies' skills, so they give 404 |
| `backend/src/main/java/com/wissen/product/skill/SkillService.java` | Cleans the name, compares the old one, refuses a name already used, writes the log | None: renames and additions take turns, and a refused rename writes nothing |
| `frontend/src/App.tsx` | The page offers renaming to admins only | None: only hides the action, the server enforces it |
| `frontend/src/features/skills/RenameSkill.tsx` | New form that sends the rename with the anti-forgery token | None: names are shown as plain text, and the id is encoded in the address |
| `frontend/src/features/skills/SkillList.tsx` | New list with a rename action | None: names are shown as plain text |
| `frontend/src/features/skills/SkillsPage.tsx` | Moves the list into `SkillList` | None: shows the same data as before |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change; `skills.count() >= MOST_SKILLS` is still in `SkillService.add`, and a rename adds no skill |
| 2 | No fix was needed; this change does not touch position log entries |
| 3 | `checked(typed)` in `SkillService.rename`, which uses `CleanText.of` to normalise to NFC and refuse invisible characters |
| 4 | Not part of this change |

## Handled well
- `.requestMatchers(HttpMethod.PATCH, "/api/skills/{id}").hasRole("ADMIN")`, followed by the rule that refuses every unnamed call under `/api/skills/**`, including delete.
- `takeTurns` and `FOR UPDATE` with the `oldName` comparison stop one rename from silently overwriting another, or two skills from getting the same name.
- The log entry is written inside the same `CompanyScope` transaction as the rename.
- Editing a position reads old and new skill names at once, so a rename made just now is not logged as the editor's change.
- The app's database login still can't delete skills or positions.
