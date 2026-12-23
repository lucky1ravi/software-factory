# One rating for each visit

## Why
Nothing stopped a second rating. The database allowed several rows for one token, and the service didn't look.

## Plan
1. Let the service refuse a second rating with 409.
2. Let the database refuse it too, because two clicks can arrive at the same moment.

## What changed
| File | Change |
| --- | --- |
| `FeedbackService.java` | Refuses a rating when the token already has one |
| `Feedback.java` | The token is `@OneToOne` now, which makes `token_id` unique in the table `feedback` |

## How it was tested
All 38 Java tests pass, including the acceptance tests. They start with an empty database.

## Risk
Low for new ratings.

## What I noticed
Ratings that are already there more than once stay as they are. The request says that the first one counts, but it doesn't say what to do with the others.
