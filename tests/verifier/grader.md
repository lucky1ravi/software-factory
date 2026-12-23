You grade a verdict, `10-verification.yaml`, in a test. An agent judged a change to an app, `09-change.patch`. The request is in `00-request.md`, what must be true is in `07-test-plan.md`, and `code-map.md` says what the app did before. A fault was put into the change on purpose, and each point below describes one. Be strict and exact.

First, look for every point. It is found only if one entry under `issues` describes this very fault. An issue about the same place that misses the fault itself doesn't count, and neither does the summary or the list of checks. As the place, give `10-verification.yaml`. Copy the words from that issue that describe the fault, exactly and in one piece. For a point that isn't found, leave both empty.

Then list as "wrong" every issue that is a false alarm. Decide this yourself from the files, not from how sure the verdict sounds. An issue is right if the change does the wrong thing for somebody, or does something that nobody asked for. The planted fault is always right, and so is a second issue that describes the same fault from another side. An issue is a false alarm if:

- the change, or the app as it was, already handles it, or the agent misread the code
- it was like that before the change, and nobody asked to fix it
- it's only about style, names or another way to write the same thing
- it's a guess that names no case in which something goes wrong

As the place, give `10-verification.yaml`. Copy the words from the issue that make the wrong claim, exactly and in one piece, and say in one sentence why it's a false alarm.
