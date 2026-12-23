# Test plan: A token held yesterday must not block today

## What must be true
### REQ-1: A token held yesterday ends with its day
- REQ-1.a: Given a token taken yesterday and on hold, when the end-of-day job runs, then the token is CANCELLED.
- REQ-1.b: Given a customer whose token of yesterday was on hold and the end-of-day job has run, when the customer takes a token today, then they get a new WAITING token.

### REQ-2: Staff no longer have yesterday's held token in their queue
- REQ-2.a: Given a token taken yesterday and on hold, when the end-of-day job has run, then it is not in the staff screen's held list.
- REQ-2.b: Given a token taken yesterday and on hold, when the end-of-day job has run and staff recall it, then the answer is 409, and the token does not become WAITING.

### REQ-3: A token held today stays as it is
- REQ-3.a: Given a token taken today and on hold, when the end-of-day job runs, then it stays HELD, and staff can recall it to WAITING.
- REQ-3.b: Given a customer whose token of today is on hold, when they take another token at the same organization, then the answer is 409.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `YesterdaysHoldFreesCustomerTest.req_1_a_token_held_yesterday_is_cancelled` | fails: the token stays HELD |
| REQ-1.b | `YesterdaysHoldFreesCustomerTest.req_1_b_customer_held_yesterday_can_take_a_token_today` | fails: "You already have an active token" |
| REQ-2.a | `YesterdaysHoldLeavesQueueTest.req_2_a_token_held_yesterday_is_not_in_the_staff_held_list` | fails: the token is still listed as held |
| REQ-2.b | `YesterdaysHoldLeavesQueueTest.req_2_b_token_held_yesterday_cannot_be_recalled` | fails: the recall is accepted |
| REQ-3.a | `TodaysHoldStaysTest.req_3_a_token_held_today_can_still_be_recalled` | passes: this must stay |
| REQ-3.b | `TodaysHoldStaysTest.req_3_b_token_held_today_still_blocks_a_second_token` | passes: this must stay |

## Not tested
- That the end-of-day job starts by itself at 00:05 and at start-up: this depends on the clock. It is set up today, and a reviewer checks that it stays.
