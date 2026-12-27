# Handover: search for users, a question before Deactivate, long names that wrap, and a safer first sign-in with a temporary password

## For users
- **Admins can find a user.** On User management, type part of a name or email in "Search by name or email". The list changes as you type. Capital letters don't matter, but accents do: "Jose" does not find "José". Deactivated users are found too. If nobody matches, it says "No users match". Empty the box to see everyone. Download CSV still holds everyone, whatever you typed.
- **Deactivate asks first.** It says "Deactivate <name>? They will be signed out and can't sign in until reactivated." Nothing happens until you press "Deactivate" there. "Cancel" leaves the person as they were.
- **A temporary password, if you already use an authenticator app:** you now enter the temporary password, then the six-digit code, and only then choose your new password. After that you are signed in. Without your phone you can use a recovery code instead of the six-digit code. That recovery code is used up even if you stop before saving the new password. You have 10 minutes after the code to save it.
- **If you have no authenticator app set up yet** (you are new, or it was reset), nothing changes: new password first, then the app.
- **Long names and emails** are shown in full on several lines, so that pages should not scroll sideways on a phone. This has not yet been looked at on a phone-sized screen (see "What is not done").

## How to show it
Use a test copy with invented people. Users can't be deleted. Have a second, non-admin test user who has already set up an authenticator, and keep their authenticator at hand.

1. Sign in as an admin and open **User management**. Type part of the test user's name: only matching users stay.
2. Type `zzz`: "No users match". Empty the box: everyone is back.
3. Press **Deactivate** for the test user. Read the question and press **Cancel**: they are still Active.
4. Press **Deactivate** again and confirm: they show as Deactivated. Open **Edit** for them and reactivate.
5. On the same Edit page, give them a temporary password of at least 12 characters.
6. Sign out. Sign in as the test user with the temporary password: you are asked for the six-digit code, not yet for a new password.
7. Enter the code, then a new password of at least 12 characters: you are signed in.

## How to run it
- No new settings, jobs, data or database change. Existing users, passwords, authenticator set-ups, recovery codes and history are kept.
- The release restarts the app, so everyone signs in again. A browser page left open from before needs a reload.
- To check a release on AWS: `curl -sSf PRODUCT_URL/actuator/health/readiness` should answer without an error (`PRODUCT_URL` is the environment's variable).
- On a computer with Docker: `docker compose up --build`, in the same folder and with the same `.env` as before. http://localhost:8080 should open and existing accounts should sign in. Never add `-v` to `docker compose down` there, because it deletes the database.
- Going back: release the earlier commit (AWS: Actions → Release → Run workflow, with that commit in `version`). No data is lost, but the old sign-in order, Deactivate without a question and the sideways scroll come back.

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| No search box, or Deactivate acts at once | The page was open since before the release | Reload the page |
| Search does not find someone with an accent in their name | Accents must match | Type the accent, or search by part of the email |
| "No users match" | Nobody's name or email holds the typed text as one piece. Two words in another order don't match | Type a shorter part, or empty the box |
| "Could not save." in the Deactivate question | No connection, or the app refused the change (for example, one active admin must remain) | Read the rest of the message. Press Cancel, or try again when connected |
| "Use a password of 12 to 128 characters." or "Choose a different password." | The new password is too short, too long or the same as the temporary one | Enter another one on the same screen. No second code is needed within the 10 minutes |
| "Sign in with your password again." | More than 10 minutes passed, or an admin changed the account meanwhile | Reload and start again with the temporary password and a new code. A used recovery code can't be used again |
| "Sign-in failed. Check your details, or try again in 15 minutes." | Wrong password or code, a deactivated account, or a lock after 5 wrong tries | Check the details. If locked, wait 15 minutes |

## What is not done
**Still to be checked**
- No record shows that anyone has looked at the pages on a 360 px screen. Please do it with a name of 100 characters without a space and an email of 254 characters: every page of each role and every sign-in step, including User management, Edit user, the Deactivate question and the Change log with its filters. Nothing should scroll sideways, names and emails should be readable in full, and both buttons of the question should be reachable. Input fields and the closed "changed by" filter may show only part of a long value. Also look at the user list on a computer with such a user in it: the other columns get narrow.
- The 10-minute limit at the new-password step has no automatic test. To try it: enter the code, wait 11 minutes, then save. It must be refused.

**Left out on purpose**
- Search or filters on other pages, search by role or status, ignoring accents, words in any order, a CSV of only the users shown, questions before actions other than Deactivate, screens narrower than 360 px.

**Old mistakes in documents, left as they were**
- `infra/README.md` gives 2 copies for production (cost table, `TASK_COUNT`, `task_count = 2`). The app keeps sign-ins in memory, so only one copy works. Use 1.

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | Nothing: what it says is still true |
| `infra/README.md` | Nothing: this work made nothing in it untrue (see the old mistake above) |
| `.env.example` | Nothing: no new setting |

No `docs` folder was found in the app.
