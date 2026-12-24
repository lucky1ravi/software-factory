# The screens

How the factory app is put together, so that a change keeps to it. Nobody but Claude has
approved this design yet: change anything that doesn't suit you.

## Rules

- **Pink means one thing:** it needs you. Nothing else is pink.
- **A run is read as phases,** cut at the gates: Scope, Design, Build, Release, Docs. A barrier
  at the end of a phase is the gate where you decide. The phase names come from the gate numbers,
  so a short route shows only its own.
- **Each thing is listed once.** Today has one row for each open run: what it is, how far it got,
  and one button.
- **Read, then decide.** At a gate, what is new since the last gate is listed right by the
  buttons, and the document opens under it.
- **By product,** under the open runs, is the one other view: one line for each app with what
  needs you, its open faults, its finished changes and what it cost.
- **It works on a phone.** Nothing scrolls sideways except wide tables.
- **Plain words,** and no colour that carries a meaning by itself: each phase also says in words
  whether it is done, under way or waiting.

## Where

`web/src/components/` has what is shared (`Track`, `phases`, `Card`, `Band`), and each page has
its folder in `web/src/features/`. The built files in `src/factory/web/static` are kept in the
repository: run `npm run build` in `web/` after a change.

To look at the screens with made-up runs: `python -m factory.web --demo`.
