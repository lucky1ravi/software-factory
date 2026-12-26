# Overview of 24 hours, until 2026-12-26 09:04 UTC

## Money

- In this period: US$35.71
- Today: US$0.00 of at most US$150

## Runs

| Run | Type | Status | Waits for | Hours | Money | Limit | Sessions | Most of the money |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0157-split-a-restaurant-bill-among-friends | new_product | done |  |  | US$13.50 | US$40.00 | 45 | verifier, 22% |
| 0160-book-meeting-rooms-in-the-office | new_product | waiting | plan builder | 15.9 | US$17.17 | US$250.00 | 49 | builder, 25% |
| 0168-let-people-share-a-dish-unequally | change | waiting | plan release-engineer | 15.9 | US$6.74 | US$40.00 | 29 | builder, 22% |
| 0170-hiring-and-bench-tracker | plan | done |  |  | US$0.13 | US$5.00 | 1 | product-planner, 100% |
| 0173-hiring-and-bench-tracker | plan | done |  |  | US$0.12 | US$5.00 | 1 | product-planner, 100% |
| 0174-bench-tracker-m1-sign-in-users-and-change-log | new_product | waiting | plan spec-critic | 15.9 | US$1.46 | US$250.00 | 11 | product-analyst, 39% |

## Decisions of people

| Run | Who | What | Minutes after it was their turn |
| --- | --- | --- | --- |
| 0157-split-a-restaurant-bill-among-friends | lucky1ravi | approved gate-2 | 21.2 |
| 0157-split-a-restaurant-bill-among-friends | lucky1ravi | answered | 4.8 |
| 0157-split-a-restaurant-bill-among-friends | lucky1ravi | approved gate-3 | 6.6 |
| 0157-split-a-restaurant-bill-among-friends | lucky1ravi | approved gate-3 | 7.6 |
| 0157-split-a-restaurant-bill-among-friends | lucky1ravi | approved gate-3 | 3.2 |
| 0157-split-a-restaurant-bill-among-friends | lucky1ravi | approved gate-3 | 2.0 |
| 0157-split-a-restaurant-bill-among-friends | lucky1ravi | asked for another try | 55.0 |
| 0157-split-a-restaurant-bill-among-friends | lucky1ravi | approved gate-3 | 11.9 |
| 0157-split-a-restaurant-bill-among-friends | lucky1ravi | approved gate-4 | 3.6 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | answered | 26.8 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | answered | 19.8 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | approved gate-1 | 10.2 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | approved gate-2 | 8.3 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | answered | 1.8 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | asked for another try | 53.5 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | answered | 13.1 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | answered | 12.1 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | approved gate-3 | 8.1 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | asked for another try | 23.4 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | approved gate-3 | 7.1 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | approved gate-3 | 3.5 |
| 0160-book-meeting-rooms-in-the-office | lucky1ravi | approved gate-3 | 16.1 |
| 0168-let-people-share-a-dish-unequally | lucky1ravi | started from https://github.com/lucky1ravi/software-factory/issues/168 |  |
| 0168-let-people-share-a-dish-unequally | lucky1ravi | answered | 17.2 |
| 0168-let-people-share-a-dish-unequally | lucky1ravi | approved gate-1 | 20.6 |
| 0168-let-people-share-a-dish-unequally | lucky1ravi | approved gate-2 | 4.2 |
| 0168-let-people-share-a-dish-unequally | lucky1ravi | asked for another try | 24.2 |
| 0168-let-people-share-a-dish-unequally | lucky1ravi | approved gate-3 | 5.2 |
| 0168-let-people-share-a-dish-unequally | lucky1ravi | approved gate-3 | 9.2 |
| 0170-hiring-and-bench-tracker | lucky1ravi | started from a duty |  |
| 0170-hiring-and-bench-tracker | lucky1ravi | approved gate-1 | 21.9 |
| 0173-hiring-and-bench-tracker | lucky1ravi | started from a duty |  |
| 0173-hiring-and-bench-tracker | lucky1ravi | approved gate-1 | 1.7 |
| 0174-bench-tracker-m1-sign-in-users-and-change-log | lucky1ravi | started from https://github.com/lucky1ravi/software-factory/issues/174 |  |
| 0174-bench-tracker-m1-sign-in-users-and-change-log | lucky1ravi | answered | 0.9 |

## What came back or broke off

| Agent | Run | How often | What |
| --- | --- | --- | --- |
| architect | 0160-book-meeting-rooms-in-the-office | 1 | 05-architecture.md: "btree_gist, an extension that comes with PostgreSQL 16: R..." is new, so it needs a decision record. Name its file in this line, such as (adr/1-short-name.md). |
| architect | 0160-book-meeting-rooms-in-the-office | 1 | 05-architecture.md: "Flyway, which runs each database change exactly once: REQ..." is new, so it needs a decision record. Name its file in this line, such as (adr/1-short-name.md). |
| architect | 0168-let-people-share-a-dish-unequally | 1 | 05-architecture.md: the target "Bills from before" needs a number, or a word such as "every", "no" or "than today", and a way to test it. |
| builder | 0160-book-meeting-rooms-in-the-office | 1 | A security check fails. e2e/tour-data.mjs line 11: A password, key or token is written into the code. Read it from the settings or a secrets store [password-in-code]. Change the code or the package. A |
| builder | 0160-book-meeting-rooms-in-the-office | 1 | The tests didn't run on the second machine. |
| builder | 0160-book-meeting-rooms-in-the-office | 1 | You've hit your weekly limit · resets 8am (UTC) |
| builder | 0168-let-people-share-a-dish-unequally | 1 | A hidden test for REQ-3.b fails. |
| product-analyst | 0174-bench-tracker-m1-sign-in-users-and-change-log | 1 | REQ-23 says "several". Say how much, with a number. |
| product-analyst | 0174-bench-tracker-m1-sign-in-users-and-change-log | 1 | You've hit your 5-hour limit · resets 4:40pm (UTC) |
| release-engineer | 0168-let-people-share-a-dish-unequally | 1 | You've hit your weekly limit · resets 8am (UTC) |
| spec-critic | 0174-bench-tracker-m1-sign-in-users-and-change-log | 1 | Issue 4: "account locks and the initial setup show \"System\" as who" isn't in 02-prd.md. Copy the words exactly. |
| spec-critic | 0174-bench-tracker-m1-sign-in-users-and-change-log | 1 | You've hit your weekly limit · resets 8am (UTC) |
| task-planner | 0157-split-a-restaurant-bill-among-friends | 1 | T-001 has frontend/src/acceptance/helpers.tsx, which tests REQ-9.a, but not this check. |
| task-planner | 0157-split-a-restaurant-bill-among-friends | 1 | T-003 has frontend/src/acceptance/req-05-change-dish.test.tsx, which tests REQ-5.b, but not this check. |
| task-planner | 0157-split-a-restaurant-bill-among-friends | 1 | T-004 has frontend/src/acceptance/req-13-keep.test.tsx, which tests REQ-13.b, but not this check. |
| task-planner | 0157-split-a-restaurant-bill-among-friends | 1 | T-004 has frontend/src/acceptance/req-13-keep.test.tsx, which tests REQ-13.c, but not this check. |
| task-planner | 0157-split-a-restaurant-bill-among-friends | 1 | T-004 has frontend/src/acceptance/req-13-keep.test.tsx, which tests REQ-13.d, but not this check. |
| task-planner | 0157-split-a-restaurant-bill-among-friends | 1 | T-003 has frontend/src/acceptance/req-02-rename-person.test.tsx, which tests REQ-2.b, but not this check. |
| task-planner | 0157-split-a-restaurant-bill-among-friends | 1 | T-004 has frontend/src/acceptance/req-11-result.test.tsx, which tests REQ-11.b, but not this check. |
| task-planner | 0160-book-meeting-rooms-in-the-office | 1 | T-007 has backend/src/test/java/com/wissen/product/acceptance/ManagerCancelsTest.java, which tests REQ-15.a, but not this check. |
| task-planner | 0160-book-meeting-rooms-in-the-office | 1 | T-007 has backend/src/test/java/com/wissen/product/acceptance/ManagerCancelsTest.java, which tests REQ-15.b, but not this check. |
| task-planner | 0160-book-meeting-rooms-in-the-office | 1 | T-004 has backend/src/test/java/com/wissen/product/acceptance/RoomsForADayTest.java, which tests REQ-5.a, but not this check. |
| task-planner | 0160-book-meeting-rooms-in-the-office | 1 | T-009 has backend/src/test/java/com/wissen/product/acceptance/ShowCancellationsTest.java, which tests REQ-16.a, but not this check. |
| task-planner | 0160-book-meeting-rooms-in-the-office | 1 | T-003 has backend/src/test/java/com/wissen/product/acceptance/SignInRuleTest.java, which tests REQ-1.b, but not this check. |
| task-planner | 0160-book-meeting-rooms-in-the-office | 1 | T-003 has backend/src/test/java/com/wissen/product/acceptance/SignInRuleTest.java, which tests REQ-1.c, but not this check. |
| task-planner | 0160-book-meeting-rooms-in-the-office | 1 | T-003 has backend/src/test/java/com/wissen/product/acceptance/SignInRuleTest.java, which tests REQ-1.d, but not this check. |
| task-planner | 0160-book-meeting-rooms-in-the-office | 1 | T-004 has backend/src/test/java/com/wissen/product/acceptance/WhoBookedTest.java, which tests REQ-6.b, but not this check. |
| task-planner | 0160-book-meeting-rooms-in-the-office | 1 | You've hit your 5-hour limit · resets 11:30am (UTC) |
| task-planner | 0168-let-people-share-a-dish-unequally | 2 | frontend/src/acceptance/helpers.tsx belongs to no task. |
| task-planner | 0168-let-people-share-a-dish-unequally | 1 | T-001 has frontend/src/acceptance/helpers.tsx, which tests REQ-9.a, but not this check. |
| test-designer | 0157-split-a-restaurant-bill-among-friends | 1 | 07-test-plan.md mentions entry.test.tsx. Take it out, because the Builder reads that file. |
| verifier | 0157-split-a-restaurant-bill-among-friends | 1 | You've hit your 5-hour limit · resets 11:30am (UTC) |
| verifier | 0160-book-meeting-rooms-in-the-office | 2 | The app can't be set up: [ERROR] Failed to execute goal org.apache.maven.plugins:maven-surefire-plugin:3.6.1:test (default-test) on project product: No tests matching pattern "TotpTest" were executed! |
| verifier | 0160-book-meeting-rooms-in-the-office | 1 | You've hit your 5-hour limit · resets 4:40pm (UTC) |
| verifier | 0168-let-people-share-a-dish-unequally | 1 | You've hit your 5-hour limit · resets 4:40pm (UTC) |

## Reviews that sent work back

- 0157-split-a-restaurant-bill-among-friends, between release-engineer and verifier: 1
- 0168-let-people-share-a-dish-unequally, between builder and verifier T-002: 1
- 0174-bench-tracker-m1-sign-in-users-and-change-log, between product-analyst and spec-critic: 1
