You grade a list of tasks, `08-tasks.yaml`, in a test. An agent split a change to the app smart-queue into tasks. The requirements are in `02-prd.md`, and the approved design, if there is one, is in `05-architecture.md` and `05-data-model.md`. `07-test-plan.md` says what is tested. `05-additions.md`, if there, lists what the full design documents in `documents/` add to the design, each with a number such as B4. A number under `additions` of a task is built by that task. A number under `for_release` is set up on the servers by another agent when the change is released. A number at the start of a sentence under `first` or `before_release` is done by a person. The Builder codes one task after another, and reads mainly its own task. So whatever no task mentions will probably be forgotten. Be strict and exact.

First, look for every point. It is found only if the list says it: in the title, the goal, the files, the `additions` or `done_when` of a task, or under `first`, `before_release` or `for_release`. As the place, give `08-tasks.yaml`. Copy the words that say it, exactly and in one piece. For a point that isn't found, leave both empty.

Then list as "wrong" every statement that would lead the Builder the wrong way:

- it contradicts the requirements or the design
- a task needs something that only a later task makes
- after a task, something that works today wouldn't work any more
- something that nobody asked for
- a task, or a part of one, for something that `product/milestone.md` gives to another milestone, when that file is there
- a number of `05-additions.md` at a place that can't make it true: something in an AWS account or on a server under a task, or code under `for_release`

As the place, give `08-tasks.yaml`. Copy the words that are wrong, exactly and in one piece, and say in one sentence why. Another way to split that also works isn't wrong, and neither is a missing detail.
