# Facts of this run

A program collected them. They are complete.

## In numbers

| What | Planned at most | Really |
| --- | --- | --- |
| Money | US$250.00 | US$31.08 |
| Working time of the agents | 1440 minutes | 311 minutes |
| From the request until now | no limit | 1.3 days |

## Agents

| Agent | Sessions | Came back | Money | Minutes |
| --- | --- | --- | --- | --- |
| 1 Intake & Router | 1 | 0 | US$0.00 | 1 |
| 2 Product Analyst | 5 | 1 | US$0.57 | 7 |
| 3 Spec Critic & Scope Guard | 6 | 1 | US$1.10 | 8 |
| 4 Prototype Builder | 2 | 0 | US$0.89 | 9 |
| 5 Architect | 2 | 0 | US$1.71 | 7 |
| 6 Security Reviewer | 12 | 1 | US$4.24 | 23 |
| 7 Test Designer | 2 | 1 | US$1.89 | 56 |
| 8 Task Planner | 4 | 1 | US$1.33 | 10 |
| 9 Builder | 19 | 5 | US$9.56 | 142 |
| 10 Verifier | 17 | 0 | US$8.32 | 42 |
| 11 Release Engineer | 2 | 0 | US$1.47 | 5 |

## What came back, and why

- product-analyst: You've hit your 5-hour limit · resets 4:40pm (UTC)
- product-analyst: REQ-23 says "several". Say how much, with a number.
- spec-critic: Issue 4: "account locks and the initial setup show \"System\" as who" isn't in 02-prd.md. Copy the words exactly.
- spec-critic: You've hit your weekly limit · resets 8am (UTC)
- security-reviewer: "GET /api/team*" is missing in the table under "## Ways in". "POST /api/team*" is missing in the table under "## Ways in". "PATCH /api/team/{id}*" is missing in the table under "## Ways in". "POST /api/team/{id}/deactivate*" is missing in the table under "## Ways in". "POST /api/team/{id}/reactivate
- test-designer: req5-sign-out.test.tsx [REQ-5.a] shows the sign-in page and no data of the person is in a table, but no such test ran. req6-ended.test.tsx [REQ-6.a] the next action shows the sign-in page is in a table, but no such test ran. req9-home.test.tsx [REQ-9.a] a recruiter sees name, role and sign-out, and 
- task-planner: T-005 has backend/src/test/java/com/wissen/product/acceptance/Req17SignOutOnChangeTest.java, which tests REQ-17.a, but not this check. T-008 has backend/src/test/java/com/wissen/product/acceptance/Req07LockTest.java, which tests REQ-7.a, but not this check. T-008 has backend/src/test/java/com/wissen
- verifier, T-003: You've hit your 5-hour limit · resets 6:20pm (UTC)
- verifier, T-004: The app can't be set up: uld not be resolved: org.springframework.boot:spring-boot-starter-parent:pom:4.2.1 (absent): Could not transfer artifact org.springframework.boot:spring-boot-starter-parent:pom:4.2.1 from/to central (https://repo.maven.apache.org/maven2): HTTP Status: 429 and 'parent.relativ
- builder, T-005: A hidden test for REQ-17.a fails. A hidden test for REQ-17.a fails.
- builder, T-006: A hidden test for REQ-17.a fails. A hidden test for REQ-17.a fails. A security check fails. backend/src/main/java/com/wissen/product/history/History.java line 88: A database query is put together from text. Use named parameters [query-built-from-text-java]. Change the code or the package. A comment 
- builder, T-007: A hidden test for REQ-17.a fails.
- builder, T-008: Offer only choices that you can carry out yourself once one is picked. Nobody can change or skip a test from your question, or judge it after a later task.
- builder, T-008: Offer only choices that you can carry out yourself once one is picked. Nobody can change or skip a test from your question, or judge it after a later task.
- Rounds between release-engineer and verifier: 1

## What people decided

- 2026-12-25 14:37 lucky1ravi: started from https://github.com/lucky1ravi/software-factory/issues/174
- 2026-12-25 14:40 lucky1ravi: answered
- 2026-12-26 13:38 lucky1ravi: approved gate-1
- 2026-12-26 14:02 lucky1ravi: approved gate-2
- 2026-12-26 15:03 lucky1ravi: answered
- 2026-12-26 15:10 lucky1ravi: answered
- 2026-12-26 15:24 lucky1ravi: approved gate-3
- 2026-12-26 15:50 lucky1ravi: approved gate-3
- 2026-12-26 18:43 lucky1ravi: approved gate-3
- 2026-12-26 19:03 lucky1ravi: approved gate-3
- 2026-12-26 19:13 lucky1ravi: answered
- 2026-12-26 19:33 lucky1ravi: approved gate-3
- 2026-12-26 20:08 lucky1ravi: approved gate-3
- 2026-12-26 20:30 lucky1ravi: approved gate-3
- 2026-12-26 20:48 lucky1ravi: asked for another try
- 2026-12-26 21:02 lucky1ravi: approved gate-3
- 2026-12-26 21:21 lucky1ravi: approved gate-3
- 2026-12-26 21:35 lucky1ravi: approved gate-4
