# Security review: See the rooms for a day, and the manager adds a person (T-003)

## In short
The change is safe: the server allows both people calls to the manager only, a new account is always a staff account, and no answer holds a password hash. There is nothing High or Medium. I read the code and ran no tests or app.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/account/AccountRepository.java` | A new query that reads all accounts, with no input from the caller | None: only the manager's call uses it |
| `backend/src/main/java/com/wissen/product/account/PeopleController.java` | New calls that list people and add a staff account | None: role checked on the server, input limited, no hash in the answer or the log |
| `backend/src/main/java/com/wissen/product/account/PeoplePage.java` | The address `/people` answers with the app's empty page | None: holds no data |
| `backend/src/main/java/com/wissen/product/booking/DayController.java` | New calls that give the rooms, today's date and the time | None: signed in only, rooms hold nothing private |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | `/api/people/**` is for the manager, `/people` is open | None: the narrower rule stands before `/api/**` |
| `e2e/tour-data.mjs` | Adds two made-up people with random passwords that aren't kept | None: no real data and no known password |
| `frontend/src/App.tsx` | Picks the screen by address and role | None: the server enforces the role |
| `frontend/src/api/client.ts` | A 401 loads the page anew | None: drops the data of an ended session |
| `frontend/src/api/types.ts` | Nothing, only types | None: no hash among the fields |
| `frontend/src/components/Layout.tsx` | A menu link to People for the manager | None: fixed addresses |
| `frontend/src/features/people/NoAccess.tsx` | Nothing, only a message | None: shows no data |
| `frontend/src/features/people/PeoplePage.tsx` | Lists people and has the form that adds one | 1 |
| `frontend/src/features/rooms/RoomsPage.tsx` | Shows the rooms for the day in the address | None: the day must match a date pattern, names are shown as plain text |
| `frontend/src/features/rooms/days.ts` | Nothing, only date names | None: no data of people |

## Threats

### 1. Low: The first password is readable on the manager's screen
- Where: `frontend/src/features/people/PeoplePage.tsx`
- Line: `<Field label="First password" name="password" autoComplete="off" />`
- Kind: See data
- How: A colleague who looks at the manager's screen while a person is added reads the email and the first password, and can sign in as that person. People can't change their own password in this version.
- Fix: Nothing has to be done now, as the data is made up. If wanted, add `type="password"` to the field.
- Test: Given the manager types a first password, when the screen is looked at, then the signs are hidden.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change. The lock after 5 wrong passwords in `SignInService` is there, also for accounts added now |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Not part of this change. `.requestCache(cache -> cache.disable())` and the token cookie are still in `SecurityConfig` |
| 5 | Not part of this change. `SignInService` still runs one password check for every try |
| 6 | For adding a person: `log.info("Account {} was added by account {}", id, manager.id())` in `PeopleController`, with the time from the structured log. Switching off and new passwords are later tasks |

## Handled well
- `.requestMatchers("/api/people/**").hasRole("MANAGER")` checks the role on the server, whatever the page shows.
- The role of a new account is fixed to staff in the code. The caller can't send one.
- The answer is built from `Person`, which has no field for the hash.
- The unique index on active emails, answered with 409, also holds when two calls come at once.
- `ActiveAccountFilter` still reads the account again on every call, the new ones included.
