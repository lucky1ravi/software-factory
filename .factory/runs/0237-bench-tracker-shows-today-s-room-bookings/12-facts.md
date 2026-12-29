# Facts of this run

A program collected them. They are complete.

## In numbers

| What | Planned at most | Really |
| --- | --- | --- |
| Money | US$40.00 | US$21.30 |
| Working time of the agents | 360 minutes | 314 minutes |
| From the request until now | no limit | 0.4 days |

## Agents

| Agent | Sessions | Came back | Money | Minutes |
| --- | --- | --- | --- | --- |
| 1 Intake & Router | 1 | 0 | US$0.03 | 1 |
| 2 Product Analyst | 4 | 1 | US$0.72 | 7 |
| 3 Spec Critic & Scope Guard | 3 | 0 | US$0.70 | 5 |
| 4 Prototype Builder | 2 | 1 | US$0.50 | 6 |
| 5 Architect | 3 | 0 | US$1.91 | 10 |
| 6 Security Reviewer | 6 | 0 | US$1.83 | 13 |
| 7 Test Designer | 5 | 3 | US$2.99 | 130 |
| 8 Task Planner | 3 | 1 | US$1.00 | 8 |
| 9 Builder | 7 | 0 | US$2.87 | 75 |
| 10 Verifier | 10 | 0 | US$5.16 | 35 |
| 11 Release Engineer | 5 | 0 | US$1.87 | 13 |
| 12 Handover & Learning | 3 | 2 | US$1.72 | 10 |

## What came back, and why

- product-analyst: REQ-7: industry.md isn't a file that a requirement can come from. REQ-14: industry.md isn't a file that a requirement can come from.
- prototype-builder: "Bench Tracker: Home" on a phone: it is too wide. This sticks out: "Screen 
Bench Tracker: Home
Bench Tracker: Today's rooms
Tod". "Bench Tracker: Today's rooms" on a phone: it is too wide. This sticks out: "Screen 
Bench Tracker: Home
Bench Tracker: Today's rooms
Tod". "Today's rooms: no bookings" 
- test-designer: REQ-10.a has no test. Add one, or a reason under "Not tested". REQ-10.b has no test. Add one, or a reason under "Not tested". REQ-10.c has no test. Add one, or a reason under "Not tested". REQ-11.a has no test. Add one, or a reason under "Not tested". REQ-11.b has no test. Add one, or a reason under
- builder, T-001: You've hit your 5-hour limit · resets 7am (UTC)
- builder, T-001: Claude refused the login, so it may have expired. Run `claude setup-token` on your computer, and save the result in this repository's Actions secrets as CLAUDE_CODE_OAUTH_TOKEN.
- test-designer: REQ-1.a has no test. Add one, or a reason under "Not tested". REQ-1.b has no test. Add one, or a reason under "Not tested". REQ-1.c has no test. Add one, or a reason under "Not tested". REQ-2.a has no test. Add one, or a reason under "Not tested". REQ-2.b has no test. Add one, or a reason under "Not
- test-designer: vitest unhandled errors: Uncaught Exception: window is not defined gives different results on the same code. Find out what it depends on.
- task-planner: frontend/src/acceptance/app.tsx belongs to no task. frontend/src/acceptance/bench.tsx belongs to no task. frontend/src/acceptance/launch.ts belongs to no task. frontend/src/acceptance/users.tsx belongs to no task.
- handover-learning: 12-code-map.md has 14382 characters. Keep it under 12000: every later run reads it.
- handover-learning: 12-lessons.md says US$20.27, but 12-facts.md doesn't.
- Rounds between release-engineer and verifier: 1
- Rounds between builder and verifier T-001: 1

## Known faults and gaps that are still there

- Bench Tracker: the text under "You can't open this page" mentions only the admin's pages. A Member who opens "Today's rooms" (REQ-10.b) would see it, although that page is not only for admins.
- [Bench Tracker] The map of the app says the text under "You can't open this page" mentions only the admin's pages. A Member refused "Today's rooms" (REQ-10.b) would probably read that wrong explanation in the built app; the prototype shows the heading alone.
- Bench Tracker runs two copies with sign-ins kept in memory. Unless its code already checks the account at every request, a person who is deactivated or loses a role on one copy may keep using Positions, Skills, users or the change log on the other. This work protects only the new call. I had no code to check it.
- Bench Tracker: someone who is deactivated and then reactivated may go on with an old session on the other copy, also on the new page, unless a deactivation raises the stored sign-in reset count. I had no code to check it.
- [Bench Tracker] Possible, not checked (no code here): with two copies and sessions in memory, someone deactivated or demoted on one copy may keep using user management, positions and CSV downloads on the other until 30 minutes unused, unless the app re-reads the user at each request. This design protects only the new call.
- T-001: Calls are not recorded until T-002 is merged. A real key set in a deployed Room Booking before then would give out names and titles with no record (kept under before_release).
- T-001: The infra/ steps under before_release are for the release and are not part of this change: the key's secret, keeping the Authorization header out of logs, and turning request sampling off. Without the secret, a deployed app refuses every call from Bench Tracker.
- T-001: The approved prototype shows the new Book dialog line as a highlighted notice (blue bar, tinted background). The app shows it as small grey text under the hours hint, so people may overlook it.
- T-001: app/.env.example still needs the APPS_BENCHTRACKER_KEY= line (kept under before_release). Someone setting up a local run from it would not learn of the key, and Bench Tracker's calls would get 401.
- T-001: `app/infra/firewall.tf` still has `sampled_requests_enabled = true` in all three places. Set it to false before a real key is set, or the firewall's request samples can show the key to our own team. It is already listed under `before_release`.
- T-002: Release step still open: `infra/` doesn't create or pass APPS_BENCHTRACKER_KEY (secrets.tf, app.tf, release-role.tf). On AWS, Room Booking would have no key and Bench Tracker's page would say "Today's bookings can't be loaded".
- T-002: Release step still open: `infra/firewall.tf` still has `sampled_requests_enabled = true` in all three places, so once a real key is set, the AWS console's sampled requests could show the Authorization header with the key.
- T-002: Release step still open: `.env.example` has no `APPS_BENCHTRACKER_KEY=` line, so someone setting up a local run isn't told how to set the key, and every call is refused.
- T-002: app/infra/firewall.tf still has sampled_requests_enabled = true in all three places. Once a real key is set, people with AWS console access could read it in sampled requests. Turn sampling off before setting the key (before_release in 08-tasks.yaml).
- Release plan, step 8: the two test bookings on staging are never cancelled. They stay on the list and use up two of that account's 3 bookings to come during UAT.
- Release plan, step 12: `$URL` was set in step 4 from staging. Set it again from production's `address` output before the check, or the call goes to staging and gets 401.
- `.env.example` still lacks the line `APPS_BENCHTRACKER_KEY=`. I may not change that file; the plan lists it as not done.
- On a first install the plan sets production to task_count = 2, as infra/README.md does, but 05-architecture.md says Room Booking stays at one container. With two copies, the sign-in limit of 30 tries a minute is counted in each copy separately, and it costs more. Decide before 'First install of production'.
- On AWS, whoever runs the apps cannot read the call record: only the app reaches the database. The plan says so under Database, but REQ-6 and duty P6 expect the record to be readable when someone asks who called.
- Step 8, 'no sample requests in the WAF console': the firewall is CloudFront-wide (Global, us-east-1), while the plan sets ap-south-1. Someone looking in Mumbai sees nothing and could tick this wrongly. With web_firewall = false there is no firewall to look at.
- The upgrade steps back up the database, but not the Terraform state or the .tfvars files (lesson L93). The state relies on the bucket versioning that infra/README.md asks for; check it is on and keep a copy of the .tfvars before step 3.
- Under Before, a missing staging or uat mark on the running commit says 'stop and get it' without saying how (release that commit to staging, then UAT sign-off). Step 5 says 'stop' if Terraform would overwrite the key, but not what to do next.
- The release plan says its `infra/` changes are done (key secret, firewall sampling off, duplicate `stickiness` block removed), but the copy of `app/` I read has none of them: `secrets.tf` has no key, `firewall.tf` still samples and `web.tf` has both blocks. Check they are on `main` before releasing.
- `infra/README.md` will be out of date once those changes are in (the key is set by a person, sample requests off). I could not edit it; the handover lists this.
- T-001: The Builder noticed this and left it as it is: Nothing else.
- T-002: PartnerApps.client(), which the rooms page doesn't use, sends a partner's key to whatever address is set, also an unencrypted one.
- T-002: No test clicked through the changed screens in a real browser. Try them yourself before you release.
- T-002: The Builder noticed this and left it as it is: - `PartnerApps.client()`, which the rooms page doesn't use, sends a key to any address, also unencrypted.
- T-002: If a usable Room Booking key is set but PRODUCT_APPS_PARTNERS_ROOMBOOKING_URL is missing, Bench Tracker doesn't start at all, so nobody can sign in. The task list asks for this, but whoever releases must set the address before putting in the real key.
- T-002: The release steps under before_release in 08-tasks.yaml are still to be done: infra/ has no Room Booking secret or address yet. Until then 'Today's rooms' on AWS only shows "Today's bookings can't be loaded".
- T-002: If a usable Room Booking key is set but no address, Bench Tracker does not start (AppLinks.java). The task asks for this, but REQ-13's suggested line says a missing address shows "Today's bookings can't be loaded". Set the address before the real key.
- infra/release-role.tf: the release role can register a task definition and pass the start-up role, so a release run could start a container that receives the key. The explicit deny stops only a direct read.
- AWS trusts the GitHub environment, not the branch (release-role.tf). Only a branch rule set by hand in GitHub keeps other branches out; infra/README.md doesn't ask for one.
- A failed Room Booking call answers 502, which counts toward the server-errors alarm (over 10 in 5 minutes), so a Room Booking outage can mail an alarm about Bench Tracker.
- PartnerApps.client(), not used by the new page, sends a partner key to any address, also unencrypted (from the T-002 build log).
- Step 3: if the setup-passwords secret was deleted after first setup, as infra/README.md says, the Terraform plan will probably also add it again, change a third IAM policy (read-setup-passwords) and replace the setup task definition. The plan's expected list names only two policy changes, so the person may hesitate. Nothing existing is destroyed.
- Step 8: NEW is released again while the secret still holds the throwaway key. The log line that step 4 expects ('isn't called: it has no usable key') won't be written this time, and the running copies keep the throwaway key until the restart in step 10.
- Watch, log line: the reason 'unusable address' (an address that isn't https://) is not listed, so a person who sees it has only the log's own words to go on.

## What people decided

- 2026-12-29 02:54 lucky1ravi: started from https://github.com/lucky1ravi/software-factory/issues/237
- 2026-12-29 03:20 lucky1ravi: answered
- 2026-12-29 04:45 lucky1ravi: approved gate-1
- 2026-12-29 04:54 lucky1ravi: answered
- 2026-12-29 05:31 lucky1ravi: approved gate-2
- 2026-12-29 06:34 lucky1ravi: asked for another try
- 2026-12-29 07:01 lucky1ravi: asked for another try
- 2026-12-29 07:24 lucky1ravi: approved gate-3
- 2026-12-29 07:51 lucky1ravi: approved gate-3
- 2026-12-29 08:17 lucky1ravi: asked for another try
- 2026-12-29 08:53 lucky1ravi: approved gate-4
- 2026-12-29 11:31 lucky1ravi: approved gate-3
- 2026-12-29 12:10 lucky1ravi: approved gate-3
