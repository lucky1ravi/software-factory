# 1. Keep the tasks in the browser's own database, IndexedDB

Status: proposed

## Context
The tasks must stay in the browser, without a server (REQ-9, REQ-11). Two open tabs must not wipe out each other's changes, and a deleted task must stay deleted (REQ-9.b, 9.d, 9.e). The page may only show what is really saved (REQ-10), with at least 1,000 tasks (REQ-16). Once people have tasks saved, moving them to another kind of storage is risky: we can't see or repair their data.

## Decision
Each task is one record in IndexedDB. Each change is one transaction that reads the saved state, changes one task and either completes or changes nothing. The browser lets writing transactions of several tabs run one after another. We use it directly, without a library.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| IndexedDB (chosen) | 0 | More code, and answers come a moment later | |
| localStorage, the whole list as one text | 0 | A tab with an old copy overwrites the changes of the other. Reading again first makes this rare, but not impossible | Doesn't surely meet REQ-9 |
| localStorage, one entry per task | 0 | Simplest code, and different tasks can't collide. But "still there?" and "write" are two steps, so a deleted task can come back. We'd also need our own rising numbers for "newest first" across tabs | Close, but we'd have to rebuild what IndexedDB already does |

## Consequences
- Good: the promises about two tabs and failed saves rest on the browser's transactions, not on our own locking.
- Good: the database numbers the tasks itself, which gives "newest first".
- Bad: IndexedDB is clumsy to use. All of it stays in one part, the task store.
- Bad: as with localStorage, the browser may delete the data: when the person clears it, when space is short, or in Safari possibly after 7 days of use without this page (from memory, not checked here). The page asks the browser to keep the data, but the browser decides. Only a server or an export would really help, and both are out of scope.
