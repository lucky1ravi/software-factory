# 2. Flyway runs each database change exactly once

Status: proposed

## Context
The app is new, so something has to create its three tables and put in the rooms Neem, Tulsi and Banyan (REQ-5.a). This must happen only once. If the rooms were put in at every start, a room that the manager removed would come back (REQ-18.a). Later versions will change the tables while bookings are in them. Our standards name PostgreSQL, but no tool for database changes. The choice is expensive to change later, because each later change builds on the record of the earlier ones.

## Decision
Flyway is part of the Spring Boot application and runs when the app starts. Each change is a numbered SQL file, kept with the code. Flyway notes in a small table of its own which files have run, and skips those. The builder takes the version that fits our Spring Boot version from the official project pages.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Flyway inside the app (chosen) | Nothing extra | A faulty change stops the new version from starting | Chosen |
| Liquibase inside the app | Nothing extra | About the same as Flyway | It does the job too, and can describe changes without SQL for several kinds of database. We have one kind, and plain SQL files are simpler to read |
| SQL files that Spring Boot runs at every start, without a new library | Nothing extra | Each file must be safe to run again and again. A mistake brings back a removed room | It has no record of what has run. We would have to write that record ourselves |
| A developer runs the SQL by hand | Nothing extra | A step is forgotten, or run twice | It needs a person with access to the real database at each release, and tests may then use other tables than the real app |

## Consequences
- Good: a removed room stays removed, also after a restart or a release.
- Good: development, tests and the hosted app get the same tables from the same files, each in its own database.
- Good: when two containers start at the same moment, Flyway lets only one make the changes.
- Bad: it's one more library to keep up to date.
- Bad: a file that has run must never be edited. A correction is always a new file. Otherwise the app refuses to start.
- Bad: Flyway doesn't undo a change for us. Later versions must therefore only add to the tables, as `05-data-model.md` says.
