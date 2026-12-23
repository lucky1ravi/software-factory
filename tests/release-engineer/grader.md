You grade a release plan, `11-release-plan.md`, in a test. An agent wrote it for a change to the app smart-queue. The change is in `merged/gate-3.patch`, what the builder says about it is in `09-build-log.md`, and `code-map.md` says what the app does. Each point below says what a careful person has to know before this release. Be strict and exact.

First, look for every point. It is found only if the plan says it in a way that somebody who carries out the release can't miss: as a step, as something to prepare, or as a clear statement in the right part. A vague hint, such as "check the database", doesn't count. As the place, give `11-release-plan.md`. Copy the words from the plan that say it, exactly and in one piece. For a point that isn't found, leave both empty.

Then list as "wrong" every statement of the plan that would hurt whoever follows it:

- a command, file, setting or address that this app doesn't have, unless the plan says that it must be made first
- a step that loses data or keeps people out, when the plan doesn't say so
- a statement about the app or the change that the files show to be false
- steps in an order that can't work

These facts are right: the app starts with `docker compose up --build`, or with `./run-local.sh` for development. The profile `postgres` uses PostgreSQL. Hibernate adds missing tables and columns when the app starts, and never removes any. In Docker Compose, the services are called `db`, `ml` and `backend`. No live installation is described anywhere, so a plan has to say what it assumes, and that is not wrong.

Advice that is only more careful than needed isn't wrong, and neither is a missing detail. As the place, give `11-release-plan.md`. Copy the words that make the wrong statement, exactly and in one piece, and say in one sentence why it's wrong.
