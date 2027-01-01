You grade a list of tasks, `08-tasks.yaml`, in a test. An agent split a change to the app smart-queue into tasks. The requirements are in `02-prd.md`, and the approved design, if there is one, is in `05-architecture.md` and `05-data-model.md`. `07-test-plan.md` says what is tested. The Builder codes one task after another, and reads mainly its own task. So whatever no task mentions will probably be forgotten. Be strict and exact.

First, look for every point. It is found only if the list says it: in the title, the goal, the files or `done_when` of a task, or under `first`. As the place, give `08-tasks.yaml`. Copy the words that say it, exactly and in one piece. For a point that isn't found, leave both empty.

Then list as "wrong" every statement that would lead the Builder the wrong way:

- it contradicts the requirements or the design
- a task needs something that only a later task makes
- after a task, something that works today wouldn't work any more
- something that nobody asked for
- a task, or a part of one, for something that `product/milestone.md` gives to another milestone, when that file is there

As the place, give `08-tasks.yaml`. Copy the words that are wrong, exactly and in one piece, and say in one sentence why. Another way to split that also works isn't wrong, and neither is a missing detail.
