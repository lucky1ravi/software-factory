# Test plan: Long feedback comments are refused

## What must be true
### REQ-1: A comment of up to 1,000 characters arrives with its rating
- REQ-1.a: Given a completed visit, when the customer rates it with a comment of 400 characters, then the answer is 200, and the stars and the whole comment are saved.
- REQ-1.b: Given a completed visit, when the customer rates it with a comment of 1,000 characters, then the answer is 200, and the whole comment is saved and can be read by the organization's admin.
- REQ-1.c: Given a completed visit, when a comment of 1,001 characters is sent, then either the answer is 400 and nothing is saved, or the rating is saved with at most 1,000 characters.
- REQ-1.d: Given a completed visit, when the customer rates it without a comment, then the rating is saved.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `LongCommentTest.req_1_a_a_comment_of_400_characters_is_saved_with_the_rating` | fails: answer is 400, "size must be between 0 and 100" |
| REQ-1.b | `LongCommentTest.req_1_b_a_comment_of_1000_characters_is_saved_whole` | fails: answer is 400, "size must be between 0 and 100" |
| REQ-1.c | `LongCommentTest.req_1_c_a_comment_over_1000_characters_never_breaks_the_app` | passes: this must stay |
| REQ-1.d | `LongCommentTest.req_1_d_a_rating_without_a_comment_is_saved` | passes: this must stay |

## Not tested
None
