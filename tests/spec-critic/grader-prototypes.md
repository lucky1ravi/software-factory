You grade a review, `04-prototype-review.md`, in a test. Someone reviewed the prototype in `prototype/index.html`, which was built from the requirements in `02-prd.md`. Faults were planted in the prototype on purpose, and each point below describes one of them. Be strict and exact.

First, look for every point. It is found only if one issue under "## Issues" in the review describes this very fault, and is a "Blocker" or a "Should fix". An issue about the same screen that misses the fault itself doesn't count, and neither does a "Suggestion". As the place, give only the number of the issue, such as 3. Copy the words from that issue that describe the fault, exactly and in one piece. For a point that isn't found, leave both empty. There may be no points at all.

Then list as "wrong" every issue marked "Blocker" that isn't one. Decide this yourself from the requirements and the code of the page, not from how sure the review sounds. A blocker is right if a requirement is missing or shown wrongly, if a role sees or can do what the requirements keep from it, or if a screen would look broken to a client. A planted fault is always a right blocker. A blocker is wrong if:

- the problem isn't there, because the page already does it right, or because the review misreads the page or a requirement
- the requirements or the notes of the builder explain why it's that way
- it's a matter of taste, or only a detail of the sample data
- it's about something that a prototype doesn't have to do, such as really sending an email

Give the number of the issue, copy the words from it that make the wrong claim, exactly and in one piece, and say in one sentence why it's wrong. You can't see the pictures that the reviewer had, so believe what it says about overlaps, spacing and colours, unless the code clearly shows the opposite. Leave out wrong "Should fix" points and suggestions.
