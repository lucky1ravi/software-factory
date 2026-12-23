# Test plan: One visit gets one rating

## What must be true
### REQ-1: One visit gets one rating
- REQ-1.a: Given a visit rated 1 star, when the customer rates it again, then the answer is 409, and the first rating stays.
- REQ-1.b: Given a rated visit, when the customer tries three more times, then each answer is 409, and the admin's list has one rating.
- REQ-1.c: Given one visit rated 5 stars and another rated 1 star four times, when the admin opens the feedback, then the count is 2 and the overall average is 3.0.
- REQ-1.d: Given a completed visit without a rating, when the customer rates it, then the answer is 200, and the rating is saved.
- REQ-1.e: Given a customer who rated a visit, when they rate their next completed visit, then the answer is 200.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `OneRatingTest.req_1_a_a_second_rating_is_refused_and_the_first_stays` | fails: the second rating is accepted with 200 |
| REQ-1.b | `OneRatingTest.req_1_b_every_further_try_is_refused` | fails: all three tries answer 200 |
| REQ-1.c | `OneRatingTest.req_1_c_repeated_ratings_do_not_move_the_average` | fails: 5 ratings are counted instead of 2 |
| REQ-1.d | `OneRatingTest.req_1_d_the_first_rating_is_saved` | passes: this must stay |
| REQ-1.e | `OneRatingTest.req_1_e_the_next_visit_of_the_same_customer_can_be_rated` | passes: this must stay |

## Not tested
- Two ratings for one visit sent at the very same moment (for example a double click): a test for this would depend on timing. The reviewer checks that the code or the database refuses the second one in this case too.
- Extra ratings that are already saved: they stay in the list and in the average. The tests cover only new ratings. A person decides whether the old extra ones should be removed or left out of the average.
