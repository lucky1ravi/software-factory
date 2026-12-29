# The screens

How the factory app is put together, so that a change keeps to it. Approved on
28 December 2026.

## Rules

- **Pink means one thing:** it needs you. Nothing else is pink.
- **A run is read as phases,** cut at the gates: Scope, Design, Build, Release, Docs. A barrier
  at the end of a phase is the gate where you decide. The phase names come from the gate numbers,
  so a short route shows only its own.
- **Each thing is listed once.** Today has one row for each open run: what it is, how far it got,
  and one button.
- **Read, then decide.** At a gate, what is new since the last gate is listed right by the
  buttons, and the document opens under it.
- **A gate is reviewed one thing at a time.** What needs a person's judgement comes first, then
  the numbers, the known faults and the small rules by theme. A person changes only what is
  wrong. Nothing is left out: a point that fits nowhere still gets a place. Two reports of one
  fault are one entry, with the words of both. What a person knew at the last approval is folded
  away. The last page shows every choice, what stays as it is, and
  what can be done with it.
- **By product,** under the open runs, is the one other view: one line for each app with what
  needs you, its open faults, its finished changes and what it cost.
- **It works on a phone.** Nothing scrolls sideways except wide tables.
- **Plain words,** and no colour that carries a meaning by itself: each phase also says in words
  whether it is done, under way or waiting.

## Where

`web/src/components/` has what is shared (`Track`, `phases`, `Card`, `Band`), and each page has
its folder in `web/src/features/`. `src/factory/review.py` sorts what a gate shows, and
`web/src/features/review/` shows it. The built files in `src/factory/web/static` are kept in the
repository: run `npm run build` in `web/` after a change.

To look at the screens with made-up runs: `python -m factory.web --demo`.
