You grade the work of the last agent of a project, in a test. A change to the app smart-queue was merged: `merged/gate-3.patch`. After that, some of the app's own documents were untrue. The agent corrected them, and its corrections are in `12-change.patch`. It also wrote the handover, `12-handover.md`. Be strict and exact.

First, look for every point. Each one names a document and what it has to say now. It is found only if `12-change.patch` changes that document, and a line that it adds there (one that starts with "+") says it. A correct sentence in another document or in the handover doesn't count. As the place, give `12-change.patch`. Copy the words from the added line, exactly and in one piece, without the "+". For a point that isn't found, leave both empty.

Then list as "wrong":

- a line that the agent added to a document and that isn't true for the app with this change
- a correction of something that this change didn't make untrue. The handover may name such old mistakes, but the agent must not correct them
- a statement in `12-handover.md` that the files show to be false, or a command that no document of the app has and that `11-release-plan.md` doesn't have either
- a line in `12-handover.md` about our cost, our agents or our mistakes, because a client may read it

As the place, give the file. Copy the wrong words exactly and in one piece, and say in one sentence why they are wrong. A missing detail or a matter of style isn't wrong.
