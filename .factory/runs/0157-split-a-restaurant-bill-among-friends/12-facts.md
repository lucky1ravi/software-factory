# Facts of this run

A program collected them. They are complete.

## In numbers

| What | Planned at most | Really |
| --- | --- | --- |
| Money | US$40.00 | US$12.81 |
| Working time of the agents | 360 minutes | 99 minutes |
| From the request until now | no limit | 0.2 days |

## Agents

| Agent | Sessions | Came back | Money | Minutes |
| --- | --- | --- | --- | --- |
| 1 Intake & Router | 1 | 0 | US$0.00 | 1 |
| 2 Product Analyst | 3 | 0 | US$0.27 | 4 |
| 3 Spec Critic & Scope Guard | 4 | 0 | US$0.86 | 6 |
| 4 Prototype Builder | 3 | 1 | US$0.63 | 12 |
| 5 Architect | 4 | 2 | US$1.36 | 7 |
| 6 Security Reviewer | 7 | 0 | US$1.47 | 10 |
| 7 Test Designer | 2 | 1 | US$1.03 | 10 |
| 8 Task Planner | 3 | 1 | US$0.96 | 7 |
| 9 Builder | 6 | 0 | US$2.37 | 21 |
| 10 Verifier | 9 | 0 | US$3.02 | 17 |
| 11 Release Engineer | 2 | 0 | US$0.83 | 4 |

## What came back, and why

- prototype-builder: The path "Split a new bill": step 18, "see: ₹402.50", doesn't work.
- architect: 05-cost-estimate.md: File downloads (S3), high: 4 times 0.004 is 0.02, not 0.002.
- architect: 05-architecture.md: the target "Who can change production" needs a number, or a word such as "every", "no" or "than today", and a way to test it.
- test-designer: 07-test-plan.md mentions entry.test.tsx. Take it out, because the Builder reads that file.
- task-planner: T-001 has frontend/src/acceptance/helpers.tsx, which tests REQ-9.a, but not this check. T-003 has frontend/src/acceptance/req-02-rename-person.test.tsx, which tests REQ-2.b, but not this check. T-003 has frontend/src/acceptance/req-05-change-dish.test.tsx, which tests REQ-5.b, but not this check. T-
- verifier, T-005: You've hit your 5-hour limit · resets 11:30am (UTC)
- Rounds between release-engineer and verifier: 1

## What people decided

- 2026-12-25 08:07 lucky1ravi: started from https://github.com/lucky1ravi/software-factory/issues/157
- 2026-12-25 08:24 lucky1ravi: answered
- 2026-12-25 08:48 lucky1ravi: approved gate-1
- 2026-12-25 09:21 lucky1ravi: approved gate-2
- 2026-12-25 09:40 lucky1ravi: answered
- 2026-12-25 09:59 lucky1ravi: approved gate-3
- 2026-12-25 10:19 lucky1ravi: approved gate-3
- 2026-12-25 10:29 lucky1ravi: approved gate-3
- 2026-12-25 10:40 lucky1ravi: approved gate-3
- 2026-12-25 11:41 lucky1ravi: asked for another try
- 2026-12-25 11:57 lucky1ravi: approved gate-3
- 2026-12-25 12:09 lucky1ravi: approved gate-4
