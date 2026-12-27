# Facts of this run

A program collected them. They are complete.

## In numbers

| What | Planned at most | Really |
| --- | --- | --- |
| Money | US$250.00 | US$12.20 |
| Working time of the agents | 1440 minutes | 250 minutes |
| From the request until now | no limit | 0.2 days |

## Agents

| Agent | Sessions | Came back | Money | Minutes |
| --- | --- | --- | --- | --- |
| 1 Intake & Router | 1 | 0 | US$0.00 | 1 |
| 2 Product Analyst | 2 | 0 | US$0.23 | 3 |
| 3 Spec Critic & Scope Guard | 2 | 0 | US$0.43 | 4 |
| 4 Prototype Builder | 1 | 0 | US$0.34 | 4 |
| 5 Architect | 1 | 0 | US$1.45 | 3 |
| 6 Security Reviewer | 6 | 0 | US$0.99 | 9 |
| 7 Test Designer | 2 | 1 | US$1.18 | 35 |
| 8 Task Planner | 3 | 1 | US$0.64 | 6 |
| 9 Builder | 13 | 6 | US$3.55 | 166 |
| 10 Verifier | 7 | 0 | US$2.57 | 14 |
| 11 Release Engineer | 2 | 0 | US$0.82 | 5 |

## What came back, and why

- test-designer: BookingRulesHeldOutTest: req_7_a_the_first_and_last_step_and_100_characters_are_allowed isn't in 07-test-plan.md or 07-held-out.md. BookingRulesHeldOutTest: req_11_b_the_manager_cannot_book_the_15th_day isn't in 07-test-plan.md or 07-held-out.md. BookingRulesHeldOutTest: req_8_d_a_repeated_third_boo
- task-planner: T-002 has backend/src/test/java/com/wissen/product/acceptance/ScreenShownTest.java, which tests REQ-4.a, but not this check. T-002 has backend/src/test/java/com/wissen/product/acceptance/ScreenShownTest.java, which tests REQ-4.d, but not this check.
- builder, T-001: A hidden test for REQ-9.b fails.
- builder, T-002: A hidden test for REQ-9.b fails.
- builder, T-003: The tests didn't run on the second machine.
- builder, T-003: A hidden test for REQ-9.b fails.
- builder, T-004: changed files outside its list: backend/src/test/java/com/wissen/product/acceptance/heldout/BookingRulesHeldOutTest.java. The changes are thrown away.
- builder, T-004: changed files outside its list: backend/src/test/java/com/wissen/product/acceptance/heldout/BookingRulesHeldOutTest.java. The changes are thrown away.
- builder, T-004: A hidden test for REQ-9.b fails.
- Rounds between release-engineer and verifier: 1

## What people decided

- 2026-12-27 01:34 lucky1ravi: started from https://github.com/lucky1ravi/software-factory/issues/189
- 2026-12-27 01:37 lucky1ravi: answered
- 2026-12-27 01:56 lucky1ravi: approved gate-1
- 2026-12-27 02:06 lucky1ravi: approved gate-2
- 2026-12-27 02:51 lucky1ravi: answered
- 2026-12-27 03:22 lucky1ravi: approved gate-3
- 2026-12-27 04:05 lucky1ravi: approved gate-3
- 2026-12-27 04:54 lucky1ravi: approved gate-3
- 2026-12-27 05:17 lucky1ravi: resumed
- 2026-12-27 05:46 lucky1ravi: resumed
- 2026-12-27 06:19 lucky1ravi: answered
- 2026-12-27 06:38 lucky1ravi: approved gate-3
- 2026-12-27 06:55 lucky1ravi: approved gate-3
- 2026-12-27 07:14 lucky1ravi: approved gate-4
