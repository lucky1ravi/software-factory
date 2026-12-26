## 2026-12-25T14:40:49+00:00, lucky1ravi

1. Keep the authenticator-app code at sign-in? Your request names email and password; the ready-made starting app also asks for a six-digit code. (suggested: Yes, for everyone, with 10 recovery codes; the admin can reset it for a lost phone)
   - Choose one: Yes, for everyone, with 10 recovery codes; the admin can reset it for a lost phone | No, email and password only
2. What happens after repeated failed sign-ins? (suggested: 5 wrong tries lock the account for 15 minutes; no early unlock)
   - Choose one: 5 wrong tries lock the account for 15 minutes; no early unlock | 5 wrong tries lock the account for 15 minutes; the admin can unlock it earlier
3. When does a sign-in end by itself? (suggested: After 30 minutes without use)
   - Choose one: After 30 minutes without use | After 8 hours without use
4. What are the password rules? (suggested: At least 12 characters. The admin types the temporary password, which works until it is replaced. Users change their password only when they have been given a temporary one.)
5. When the admin changes a signed-in person's role, email or password, what happens? (suggested: That person is signed out at once; nobody is sent a message)
   - Choose one: That person is signed out at once; nobody is sent a message | The change applies at their next action without signing them out, except a new password, which signs them out
6. Which sample users are set up, and how is an admin who can't sign in helped? (suggested: 2 admins, so one can help the other, 3 recruiters and 3 delivery managers, one of these users deactivated, all with made-up names and @​example.com addresses.)
7. The log records changes to users and passwords, never showing a password. What else goes in it? (suggested: Sign-in resets and account locks; not sign-ins or downloads)
   - Choose one: Sign-in resets and account locks; not sign-ins or downloads | Sign-in resets, account locks, sign-ins and downloads | Nothing else
8. How does the change log list work? (suggested: Newest first, 50 per page. Filter by a from and to date, the person who made the change, and the kind of record. The download holds all entries that match the filter. Times show in the viewer's local time, and in UTC in the CSV.)
9. What do recruiters and delivery managers see after signing in, while there are no other modules yet? (suggested: A home page with their name, their role and sign-out.)
10. Which devices must work? (suggested: Current browsers on computers and on phones from 360 px wide; online only)
   - Choose one: Current browsers on computers and on phones from 360 px wide; online only | Computers only; online only

Answer: Use your suggested answers.

## 2026-12-26T15:03:51+00:00, lucky1ravi

1. The design says the new setup command replaces the starter's first-admin setting. CI's browser test signs in with that setting, and the Builder may not change CI. Should the code keep it for local runs and CI, and remove it only from the AWS settings before release? If it stays on AWS, setup would find a user and create no sample users. (suggested: Keep it for local and CI; remove it from AWS before release)
   - Choose one: Keep it for local and CI; remove it from AWS before release | Remove it; a person changes CI, compose and the browser test to use setup

Answer: Use your suggested answers.

## 2026-12-26T15:10:14+00:00, lucky1ravi

1. Do this before the first task, then say so: In app/e2e/journey.spec.ts, which the Builder may not change and which clicks the old Team and History screens, delete lines 60 to 77 (from `await page.getByRole("link", { name: "Team" }).click();` through `await accessible(page, "history");`), so that it still signs in, checks the home page and signs out.
   - Choose one: It is done | Not done yet: go on without it

Answer: 1: My choice: It is done

## 2026-12-26T19:13:24+00:00, lucky1ravi

1. The app's own test TeamTest.aSwitchedOffPersonIsOutAtOnce (backend/src/test/java/com/wissen/product/account/TeamTest.java, line 128) expects 400 when the only admin deactivates themselves. REQ-18 and the approved design want 409 LAST_ADMIN. May I change that one line from status().isBadRequest() to status().isConflict()? With other active admins, deactivating yourself stays refused with 400, as today. (suggested: Yes, change that line to expect 409)
   - Choose one: Yes, change that line to expect 409 | No, leave it; I will change the request or stop the run

Answer: Use your suggested answers.

