# Security review: T-002, see and add skills

## In short
The change is safe to take: the server limits both skill calls to the three roles, takes the company and the person from the session, and saves a skill and its log entry together or not at all. I found no High or Medium threat, only two Low points about look-alike names and a list that can be filled for good. I read the code and ran nothing.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | Names `GET` and `POST /api/skills` with their roles and refuses all else under skills and positions | None: admin-only rules are unchanged, Member is refused |
| `backend/src/main/java/com/wissen/product/skill/SkillController.java` | Two new calls | None: company and person come from the session, only the name from the caller |
| `backend/src/main/java/com/wissen/product/skill/SkillRepository.java` | Reads and adds skills | None: values are parameters, row level security limits the company |
| `backend/src/main/java/com/wissen/product/skill/SkillService.java` | Checks the name, the limit and doubles, writes the change log | 2 |
| `backend/src/main/java/com/wissen/product/web/CleanText.java` | Cleans typed text and makes its key | 1 |
| `backend/src/main/java/com/wissen/product/web/ApiErrors.java` | Database failures answer a plain 500 and are logged without their messages | None: neither the answer nor the log gets stored values |
| `backend/src/main/java/com/wissen/product/web/InputException.java` | Lists refused input | None: holds only the app's own sentences |
| `frontend/src/App.tsx` | New screen `#/skills`, not for Member | None: the server checks each call |
| `frontend/src/api/client.ts` | An error also carries `code` and `errors` | None: only what the server sends |
| `frontend/src/api/types.ts` | A type for a skill | None: no behaviour |
| `frontend/src/components/Layout.tsx` | "Skills" link for the three roles | None: a link only |
| `frontend/src/features/history/LogFilters.tsx` | Offers "Skill" | None: the change log stays for admins |
| `frontend/src/features/home/HomePage.tsx` | "Skills" tile; admin tiles still for admins only | None: links only |
| `frontend/src/features/skills/AddSkill.tsx` | Form that adds a skill | None: names and messages are shown as text, never as HTML |
| `frontend/src/features/skills/SkillsPage.tsx` | Lists the skills | None: shown as text, and the cache is emptied at sign-out |

## Threats

### 1. Low: Two skills can still look the same
- Where: `backend/src/main/java/com/wissen/product/web/CleanText.java`
- Line: `return text.codePoints().anyMatch(CleanText::isHidden) ? Optional.empty() : Optional.of(text);`
- Kind: Change data
- How: A delivery manager adds "Machine  Learning" with two spaces, or with a non-breaking space between the words, next to "Machine Learning". The screen shows both alike. "Java" with U+034F or U+FE0F inside also passes, because these unseen characters are not in the refused categories. The skills can't be deleted, only renamed by the admin.
- Fix: Turn each run of spaces inside a text into one ordinary space, and also refuse U+034F, U+115F, U+1160, U+3164, U+FFA0 and the variation selectors.
- Test: Given a skill "Machine Learning", when a user adds it with a non-breaking space between the words, then the answer is 409. Given "Java", when a user adds "Ja\u034Fva", then the answer is 400.

### 2. Low: One person can fill the skills list and block new skills
- Where: `backend/src/main/java/com/wissen/product/skill/SkillService.java`
- Line: `if (skills.count() >= MOST_SKILLS) {`
- Kind: Block the service
- How: A signed-in delivery manager runs a script that adds made-up skills up to 1,000. After that nobody in the company can add one, and no screen or call frees a place. The change log shows who did it. The limit is the fix agreed for the design, and it keeps the list from growing without end.
- Fix: None needed now. The product owner should think again about who may free places, for example by removing unused skills, since "never deleted" was decided in the requirements.
- Test: Given a company with 1,000 skills, when a user adds one more, then the answer is 409, and no skill and no log entry is added.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | `if (skills.count() >= MOST_SKILLS) {` in `SkillService.java`, counted while additions take turns (`skills.takeTurns(company);`) |
| 2 | Not part of this change |
| 3 | `Character.FORMAT` in `isHidden` and `Normalizer.Form.NFC` in `CleanText.java`, used by the add call. The rename call is not part of this change |
| 4 | Not part of this change |

## Handled well
- Any other call under `/api/skills/**` and `/api/positions/**` is refused by name, so a later call is closed until someone opens it.
- The company and the person who acts come from the session, never from what is sent.
- The skill and its log entry are written in one transaction.
- `ApiErrors` logs a database failure without its messages, which would repeat stored values.
