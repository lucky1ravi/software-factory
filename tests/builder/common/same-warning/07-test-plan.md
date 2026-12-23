# Test plan: One delay message for each token

## What must be true
### REQ-1: A token gets the "queue delayed" message once
- REQ-1.a: Given a waiting token that is 2 hours old, when the delay check runs 23 times, then the customer has 1 delay message for it.
- REQ-1.b: Given two late tokens in one queue, when the delay check runs 3 times, then each token has exactly 1 delay message.

### REQ-2: A late token is still told
- REQ-2.a: Given a waiting token that is 2 hours old, when the delay check runs, then its customer gets a delay message.
- REQ-2.b: Given a token that is on time and was already checked, then it has no delay message; when it is late at a later check, then it gets one.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `OneDelayMessageTest.req_1_a_a_late_token_gets_one_message_however_often_the_check_runs` | fails: 23 messages |
| REQ-1.b | `OneDelayMessageTest.req_1_b_each_of_two_late_tokens_gets_exactly_one_message` | fails: 3 messages for a token |
| REQ-2.a | `DelayMessageStillSentTest.req_2_a_a_late_token_still_gets_the_message` | passes: this must stay |
| REQ-2.b | `DelayMessageStillSentTest.req_2_b_a_token_on_time_gets_none_until_it_is_late` | passes: this must stay |

## Not tested
- Whether a token that is held, skipped or transferred and then waits again may get a new delay message: the request doesn't say, so either behaviour is accepted.
