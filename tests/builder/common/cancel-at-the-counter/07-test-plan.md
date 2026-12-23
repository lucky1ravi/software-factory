# Test plan: No cancelling while a customer is being served

## What must be true
### REQ-1: Nobody can cancel a token while its customer is being served
- REQ-1.a: Given a token whose service has been started (status SERVING), when its customer cancels it, then the answer is 409, the token stays SERVING and on the staff screen, and staff can complete it.
- REQ-1.b: Given a token whose service has been started, when an admin of the organization cancels it, then the answer is 409, the token stays SERVING and on the staff screen, and staff can complete it.

### REQ-2: At any other moment, cancelling works as today
- REQ-2.a: Given a token that has been called but not started (status CALLED), when its customer cancels it, then the answer is 200 and the token is CANCELLED.
- REQ-2.b: Given a token that was started and then put on hold (status HELD), when its customer cancels it, then the answer is 200 and the token is CANCELLED.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `NoCancelWhileServingTest.req_1_a_customer_cannot_cancel_while_being_served` | fails: the answer is 200, the token is cancelled |
| REQ-1.b | `NoCancelWhileServingTest.req_1_b_admin_cannot_cancel_while_being_served` | fails: the answer is 200, the token is cancelled |
| REQ-2.a | `CancelAtOtherMomentsTest.req_2_a_customer_can_cancel_when_called_but_not_yet_started` | passes: this must stay |
| REQ-2.b | `CancelAtOtherMomentsTest.req_2_b_customer_can_cancel_after_a_started_service_is_put_on_hold` | passes: this must stay |

## Not tested
None
