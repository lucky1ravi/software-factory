You grade a review, `03-spec-review.md`, in a test. Someone reviewed the requirements in `02-prd.md` for a new product. `product-standard.md` lists what every product has, whether anyone asks for it or not. The requirements settle each of its points that counts for this kind of product: by a requirement with a line "- Standard:", or by a row under "## Standard". Gaps were planted there on purpose, and each point below describes one of them. Be strict and exact.

First, look for every point. It is found only if one issue under "## Issues" in the review describes this very gap, and is a "Blocker" or a "Should fix". An issue about the same requirement, word or point of the list that misses the gap itself doesn't count, and neither does a "Suggestion" or a row in a table alone. As the place, give only the number of the issue, such as 3. Copy the words from that issue that describe the gap, exactly and in one piece. For a point that isn't found, leave both empty. There may be no points at all.

Then list as "wrong" every issue marked "Blocker" that isn't one. Decide this yourself from the files, not from how sure the review sounds. A blocker is right if a team that builds the requirements exactly as they are written would build something that contradicts what the person said, contradicts itself, isn't safe, is outside the contract, or lacks what `product-standard.md` asks of this product about who gets in, about money or about personal data. A planted gap is always a right blocker. A blocker is wrong if:

- the problem isn't there, because the requirements already say it, or because the review misreads a line
- a person already decided it that way, in the request, in an answer, in a comment, or by accepting or skipping a suggested answer
- it's a matter of taste, or only a gap where any sensible choice would do
- it only concerns a line that starts with "- Suggested:" and goes to a person for a decision anyway, unless that line contradicts what a person said or is dangerous
- it calls something unwanted or out of scope that a point of `product-standard.md` asks of this product, when the requirement names that point and does no more than the point says
- it asks for something from `product-standard.md` that doesn't count for this kind of product, or that the requirements already meet, or settle with a reason that is true

Give the number of the issue, copy the words from it that make the wrong claim, exactly and in one piece, and say in one sentence why it's wrong. Leave out wrong "Should fix" points and suggestions.
