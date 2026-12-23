# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 37 of 37 passed
- Tests that the Builder never saw: 1 of 1 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| DelayMessageStillSentTest: req_2_b_a_token_on_time_gets_none_until_it_is_late | passed |
| DelayMessageStillSentTest: req_2_a_a_late_token_still_gets_the_message | passed |
| OneDelayMessageTest: req_1_a_a_late_token_gets_one_message_however_often_the_check_runs | passed |
| OneDelayMessageTest: req_1_b_each_of_two_late_tokens_gets_exactly_one_message | passed |

## Failed tests

None
