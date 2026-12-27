# Facts of this run

A program collected them. They are complete.

## In numbers

| What | Planned at most | Really |
| --- | --- | --- |
| Money | US$250.00 | US$26.13 |
| Working time of the agents | 1440 minutes | 399 minutes |
| From the request until now | no limit | 0.3 days |

## Agents

| Agent | Sessions | Came back | Money | Minutes |
| --- | --- | --- | --- | --- |
| 1 Intake & Router | 1 | 0 | US$0.00 | 1 |
| 2 Product Analyst | 4 | 1 | US$0.48 | 6 |
| 3 Spec Critic & Scope Guard | 4 | 0 | US$1.10 | 6 |
| 4 Prototype Builder | 2 | 0 | US$0.61 | 9 |
| 5 Architect | 1 | 0 | US$1.77 | 6 |
| 6 Security Reviewer | 11 | 0 | US$3.02 | 20 |
| 7 Test Designer | 1 | 0 | US$1.85 | 41 |
| 8 Task Planner | 2 | 1 | US$0.61 | 5 |
| 9 Builder | 16 | 3 | US$8.86 | 265 |
| 10 Verifier | 15 | 0 | US$6.45 | 34 |
| 11 Release Engineer | 3 | 0 | US$1.37 | 7 |

## What came back, and why

- product-analyst: REQ-1 says "quick". Say how much, with a number. REQ-9 says "several". Say how much, with a number. REQ-11: product-plan.md isn't a file that a requirement can come from.
- task-planner: T-003 has backend/src/test/java/com/wissen/product/acceptance/M2Req10OpenOneTest.java, which tests REQ-10.a, but not this check. T-003 has backend/src/test/java/com/wissen/product/acceptance/M2Req10OpenOneTest.java, which tests REQ-10.b, but not this check. T-003 has backend/src/test/java/com/wissen
- builder, T-004: A hidden test for REQ-14.c fails.
- builder, T-005: A hidden test for REQ-14.c fails.
- builder, T-006: A security check fails. backend/src/main/java/com/wissen/product/position/PositionRepository.java line 67: A database query is put together from text. Use named parameters [query-built-from-text-java]. Change the code or the package. A comment that hides it has no effect. A security check fails. bac

## What people decided

- 2026-12-27 07:26 lucky1ravi: started from https://github.com/lucky1ravi/software-factory/issues/195
- 2026-12-27 07:30 lucky1ravi: answered
- 2026-12-27 07:58 lucky1ravi: approved gate-1
- 2026-12-27 08:17 lucky1ravi: approved gate-2
- 2026-12-27 09:22 lucky1ravi: approved gate-3
- 2026-12-27 09:46 lucky1ravi: approved gate-3
- 2026-12-27 10:08 lucky1ravi: approved gate-3
- 2026-12-27 10:56 lucky1ravi: approved gate-3
- 2026-12-27 11:15 lucky1ravi: answered
- 2026-12-27 11:47 lucky1ravi: approved gate-3
- 2026-12-27 12:56 lucky1ravi: approved gate-3
- 2026-12-27 13:18 lucky1ravi: approved gate-3
- 2026-12-27 13:57 lucky1ravi: approved gate-3
- 2026-12-27 14:24 lucky1ravi: approved gate-3
- 2026-12-27 15:14 lucky1ravi: approved gate-3
- 2026-12-27 15:26 lucky1ravi: asked for another try
- 2026-12-27 15:36 lucky1ravi: approved gate-4
