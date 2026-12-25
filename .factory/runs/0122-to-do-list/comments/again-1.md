From lucky1ravi to agent 11 (Release Engineer), 2026-12-25T04:34:26+00:00

Only the "Undo" part and the sentence about going back in "In short" need work. Do not go back by releasing the placeholder: the pipeline stops it, because it never passed staging and UAT. Write instead: revert the app change on main (keep the infra changes), wait for the tests, then release that new commit to staging, sign off UAT and release to production. In later releases the same.
