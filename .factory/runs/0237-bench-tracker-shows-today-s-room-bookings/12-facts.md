# Facts of this run

A program collected them. They are complete.

## In numbers

| What | Planned at most | Really |
| --- | --- | --- |
| Money | US$40.00 | US$12.04 |
| Working time of the agents | 360 minutes | 146 minutes |
| From the request until now | no limit | 0.2 days |

## Agents

| Agent | Sessions | Came back | Money | Minutes |
| --- | --- | --- | --- | --- |
| 1 Intake & Router | 1 | 0 | US$0.03 | 1 |
| 2 Product Analyst | 4 | 1 | US$0.72 | 7 |
| 3 Spec Critic & Scope Guard | 3 | 0 | US$0.70 | 5 |
| 4 Prototype Builder | 2 | 1 | US$0.50 | 6 |
| 5 Architect | 3 | 0 | US$1.91 | 10 |
| 6 Security Reviewer | 4 | 0 | US$1.18 | 8 |
| 7 Test Designer | 2 | 1 | US$1.14 | 36 |
| 8 Task Planner | 1 | 0 | US$0.40 | 3 |
| 9 Builder | 4 | 0 | US$1.19 | 35 |
| 10 Verifier | 6 | 0 | US$3.16 | 25 |
| 11 Release Engineer | 4 | 0 | US$1.12 | 9 |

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
- Rounds between release-engineer and verifier: 1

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
