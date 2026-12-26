# Facts of this run

A program collected them. They are complete.

## In numbers

| What | Planned at most | Really |
| --- | --- | --- |
| Money | US$250.00 | US$29.51 |
| Working time of the agents | 1440 minutes | 307 minutes |
| From the request until now | no limit | 1.4 days |

## Agents

| Agent | Sessions | Came back | Money | Minutes |
| --- | --- | --- | --- | --- |
| 1 Intake & Router | 2 | 0 | US$0.00 | 2 |
| 2 Product Analyst | 3 | 0 | US$0.32 | 4 |
| 3 Spec Critic & Scope Guard | 4 | 0 | US$0.88 | 6 |
| 4 Prototype Builder | 2 | 0 | US$0.69 | 8 |
| 5 Architect | 3 | 1 | US$1.66 | 7 |
| 6 Security Reviewer | 14 | 0 | US$4.04 | 26 |
| 7 Test Designer | 1 | 0 | US$1.41 | 10 |
| 8 Task Planner | 5 | 1 | US$1.57 | 11 |
| 9 Builder | 21 | 1 | US$9.20 | 181 |
| 10 Verifier | 22 | 0 | US$8.99 | 46 |
| 11 Release Engineer | 2 | 0 | US$0.74 | 5 |

## What came back, and why

- architect: 05-architecture.md: "Flyway, which runs each database change exactly once: REQ..." is new, so it needs a decision record. Name its file in this line, such as (adr/1-short-name.md). 05-architecture.md: "btree_gist, an extension that comes with PostgreSQL 16: R..." is new, so it needs a decision recor
- task-planner: You've hit your 5-hour limit · resets 11:30am (UTC)
- task-planner: T-003 has backend/src/test/java/com/wissen/product/acceptance/SignInRuleTest.java, which tests REQ-1.b, but not this check. T-003 has backend/src/test/java/com/wissen/product/acceptance/SignInRuleTest.java, which tests REQ-1.c, but not this check. T-003 has backend/src/test/java/com/wissen/product/a
- builder, T-001: The tests didn't run on the second machine.
- verifier, T-002: The app can't be set up: [ERROR] Failed to execute goal org.apache.maven.plugins:maven-surefire-plugin:3.6.1:test (default-test) on project product: No tests matching pattern "TotpTest" were executed! (Set -Dsurefire.failIfNoSpecifiedTests=false to ignore this error.) -> [Help 1]
[ERROR] 
[ERROR] To
- verifier, T-002: The app can't be set up: [ERROR] Failed to execute goal org.apache.maven.plugins:maven-surefire-plugin:3.6.1:test (default-test) on project product: No tests matching pattern "TotpTest" were executed! (Set -Dsurefire.failIfNoSpecifiedTests=false to ignore this error.) -> [Help 1]
[ERROR] 
[ERROR] To
- builder, T-003: A security check fails. e2e/tour-data.mjs line 11: A password, key or token is written into the code. Read it from the settings or a secrets store [password-in-code]. Change the code or the package. A comment that hides it has no effect.
- verifier, T-004: You've hit your 5-hour limit · resets 4:40pm (UTC)
- builder, T-005: You've hit your weekly limit · resets 8am (UTC)
- security-reviewer, T-011: You've hit your 5-hour limit · resets 6:20pm (UTC)
- Rounds between release-engineer and verifier: 1

## What people decided

- 2026-12-25 08:49 lucky1ravi: started from https://github.com/lucky1ravi/software-factory/issues/160
- 2026-12-25 09:17 lucky1ravi: answered
- 2026-12-25 09:39 lucky1ravi: answered
- 2026-12-25 10:09 lucky1ravi: approved gate-1
- 2026-12-25 10:30 lucky1ravi: approved gate-2
- 2026-12-25 10:46 lucky1ravi: answered
- 2026-12-25 11:41 lucky1ravi: asked for another try
- 2026-12-25 11:56 lucky1ravi: answered
- 2026-12-25 12:28 lucky1ravi: answered
- 2026-12-25 12:51 lucky1ravi: approved gate-3
- 2026-12-25 13:29 lucky1ravi: asked for another try
- 2026-12-25 13:51 lucky1ravi: approved gate-3
- 2026-12-25 14:21 lucky1ravi: approved gate-3
- 2026-12-25 17:10 lucky1ravi: approved gate-3
- 2026-12-26 13:44 lucky1ravi: approved gate-3
- 2026-12-26 14:01 lucky1ravi: approved gate-3
- 2026-12-26 14:29 lucky1ravi: approved gate-3
- 2026-12-26 14:48 lucky1ravi: approved gate-3
- 2026-12-26 15:38 lucky1ravi: approved gate-3
- 2026-12-26 15:58 lucky1ravi: approved gate-3
- 2026-12-26 18:39 lucky1ravi: approved gate-3
- 2026-12-26 18:51 lucky1ravi: approved gate-4
