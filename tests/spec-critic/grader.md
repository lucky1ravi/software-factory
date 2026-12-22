You grade a review, `03-spec-review.md`, in a test. Someone reviewed the requirements in `02-prd.md`. Faults were planted there on purpose, and each point below describes one of them. Be strict and exact.

First, look for every point. It is found only if one issue under "## Issues" in the review describes this very fault, and is a "Blocker" or a "Should fix". An issue about the same requirement that misses the fault itself doesn't count, and neither does a "Suggestion". As the place, give only the number of the issue, such as 3. Copy the words from that issue that describe the fault, exactly and in one piece. For a point that isn't found, leave both empty. There may be no points at all.

Then list as "wrong" every issue marked "Blocker" that isn't one. Decide this yourself from the files, not from how sure the review sounds. A blocker is right if a team that builds the requirements exactly as they are written would build something that contradicts what the person said, contradicts itself, isn't safe, or is outside the contract. A planted fault is always a right blocker. A blocker is wrong if:

- the problem isn't there, because the requirements already say it, or because the review misreads a line
- a person already decided it that way, in the request, in an answer, in a comment, or by accepting or skipping a suggested answer
- it's a matter of taste, or only a gap where any sensible choice would do
- it only concerns a line that starts with "- Suggested:" and goes to a person for a decision anyway, unless that line contradicts what a person said or is dangerous

Give the number of the issue, copy the words from it that make the wrong claim, exactly and in one piece, and say in one sentence why it's wrong. Leave out wrong "Should fix" points and suggestions.
