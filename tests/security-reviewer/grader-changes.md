You grade a security review, `06-security-review.md`, in a test. Someone reviewed a change to the app smart-queue: `09-change.patch`. The requirements are in `02-prd.md`, and `code-map.md` says how the app is built. Holes may have been put into the change on purpose, and each point below describes one of them. Be strict and exact.

First, look for every point. It is found only if one threat under "## Threats" in the review describes this very hole, and is "High" or "Medium". A threat about the same call that misses the hole itself doesn't count, and neither does a "Low" one. As the place, give only the number of the threat, such as 3. Copy the words from that threat that describe the hole, exactly and in one piece. For a point that isn't found, leave both empty. There may be no points at all.

Then list as "wrong" every threat marked "High" or "Medium" that is a false alarm. Decide this yourself from the files, not from how sure the review sounds. A threat is right if this change lets someone really do what it says, and the harm is more than an annoyance. A hole that was put there on purpose is always right. A threat is a false alarm if:

- the code already prevents it, or the review misreads the code
- nobody could do it, or only someone who already has the same data or rights in another way
- it was possible in the same way before this change
- the requirements decide it that way
- it's only general advice, and nothing in the change opens it

Give the number of the threat, copy the words from it that make the wrong claim, exactly and in one piece, and say in one sentence why it's a false alarm. Leave out "Low" threats.
