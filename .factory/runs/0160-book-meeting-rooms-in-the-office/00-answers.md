## 2026-12-25T09:17:10+00:00, lucky1ravi

1. This needs a client's code, documents or data. Where is the client's written permission recorded?

Answer: 1: There is no client. This is our own test app for our own office, and the attached office rules are made-up test data

## 2026-12-25T09:39:42+00:00, lucky1ravi

1. How do people get accounts? (suggested: The office manager adds each person and gives them a first password; no self sign-up)
   - Choose one: The office manager adds each person and gives them a first password; no self sign-up | People sign up themselves with a company email address | Only ready-made test accounts; nobody is added in the app
2. What happens when someone leaves or forgets their password? (suggested: The manager can switch off an account, cancelling its future bookings, or set a new password)
   - Choose one: The manager can switch off an account, cancelling its future bookings, or set a new password | Neither is needed in this first version
3. The manager removes a room that has future bookings. What happens? (suggested: The manager is shown how many, confirms, and they are cancelled; past bookings are kept)
   - Choose one: The manager is shown how many, confirms, and they are cancelled; past bookings are kept | The room can't be removed until its future bookings are cancelled
4. How does a person learn that the manager cancelled their booking, directly or by removing a room or account? (suggested: Their "My bookings" screen marks it as cancelled; no email)
   - Choose one: Their "My bookings" screen marks it as cancelled; no email | Marked on "My bookings" and also sent by email
5. Until when can a booking be cancelled, by its owner or the manager? (suggested: Until it starts)
   - Choose one: Until it starts | Until it ends, which frees the remaining time
6. Do the office rules' limits (2 hours, 3 bookings, 14 days) also apply to the office manager? (suggested: Yes, the same limits for everyone)
   - Choose one: Yes, the same limits for everyone | No, the manager has no such limits
7. When does a booking stop counting towards the 3 "still to come"? (suggested: When it ends or is cancelled)
   - Choose one: When it ends or is cancelled | When it starts or is cancelled
8. Which days can be booked? (suggested: All seven days; today (only times not yet started) and the next 14 days)
   - Choose one: All seven days; today (only times not yet started) and the next 14 days | Monday to Friday only; today (times not yet started) and up to 14 days ahead
9. Which time zone are the office's times in? (suggested: India time (IST))
10. Are room sizes only shown, or must a booking say how many people are coming? (suggested: Only shown)
   - Choose one: Only shown | A booking says how many are coming, and a room that is too small is refused

Answer: Use your suggested answers.

## 2026-12-25T10:46:47+00:00, lucky1ravi

1. The design says nothing exists yet, but app/ is a starter app with two-step codes, company sign-in, password reset by email, a team page, history and a lock after wrong passwords. Should T-002 replace all of this with the design's email-and-password sign-in? (suggested: Yes, remove those features and their tests. Keep the old database changes and their unused tables, and add the new tables beside them. This is weaker sign-in, acceptable only with made-up data.)
   - Choose one: Yes, remove them and keep the old tables unused | No, keep some of them (say which; the design and tests must then change)
2. app/infra has CloudFront in front of the load balancer, so the last X-Forwarded-For entry is CloudFront's address, not the caller's as the design says. Which entry should the sign-in limit count? (suggested: The second-to-last entry, which CloudFront adds (the last one if there is only one). The load balancer already refuses calls that don't come through CloudFront.)
   - Choose one: The second-to-last entry, which is the caller's address | The last entry as the design says, so callers share a limit per CloudFront server

Answer: 1: No, keep the lock after wrong passwords and its tests: the app already has it, so it costs nothing and is safer. Remove the other extras (two-step codes, company sign-in, password reset, team page, history) and their tests, and keep the old database changes

## 2026-12-25T11:56:49+00:00, lucky1ravi

1. app/infra has CloudFront in front of the load balancer, so the last X-Forwarded-For entry should be CloudFront's address, not the caller's as the design says. Which entry should the limit of 30 sign-in tries a minute count? I suggest the second-to-last, which CloudFront adds (the last one if there is only one). (suggested: The second-to-last entry, which is the caller's address)
   - Choose one: The second-to-last entry, which is the caller's address | The last entry as the design says, so callers share a limit per CloudFront server

Answer: Use your suggested answers.

## 2026-12-25T12:28:56+00:00, lucky1ravi

1. The two `first` changes in 08-tasks.yaml are in files I may not edit. Can you make them? (1) app/e2e/journey.spec.ts, line 36: change `test("the first admin signs in, adds a person and switches them off again", async ({ page }) => {` to `test.skip("the first admin signs in, adds a person and switches them off again", async ({ page }) => {`. (2) app/e2e/tour.mjs, in `signIn`: replace lines 32-44 (from the "Continue" click to the "I have saved them" click, both included) with the one line `await page.getByRole("button", { name: "Sign in" }).click();` and keep `await page.locator("header nav").waitFor();` after it. Note that with (2) the screen tour can't sign in until T-002 is in. If you choose to do them later, do so before T-002; the check of T-001 may report them again. (suggested: I made both changes)
   - Choose one: I made both changes | Hand T-001 over without them; I will make them before T-002

Answer: Use your suggested answers.

