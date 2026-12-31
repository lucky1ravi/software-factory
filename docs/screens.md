# The screens

How the factory app is put together, so that a change keeps to it. The first design was approved on
28 December 2026. The frame, the review, the questions and the look were made anew on 30 December,
after the first real review.

## Rules

- **Pink means one thing:** it needs you. Nothing else is pink. A blue edge around an answer means
  that it is chosen, so the mouse over another one doesn't make a blue edge.
- **The frame stays.** The menu and the line at the top are on every page, also in a review. Only
  signing in has none. The menu folds to its pictures, with the button at its top left or Ctrl+B.
  On a phone it comes out from the side. The app remembers on each device how a person left it.
- **What opens something closes it.** The button that shows and hides a part of the page never
  moves, and nothing lies over it. So another click on the same spot undoes the first one: for the
  menu, for the list of documents and for the activity. (On a phone, the activity covers the whole
  window and has a button of its own to close it.)
- **All the room is used.** A text goes to the edge of its card, and the pages start right beside
  the menu, without empty strips. In a document the letters grow with the width, because long
  lines of small letters are hard to follow. In its tables, short columns stay on one line and
  names such as REQ-12 are never broken (`web/src/components/wrapping.ts`).
- **One request is one place,** with its parts as tabs: Overview, Questions or Review, Documents.
  What happened (Activity) stands beside the overview, can be closed there, and comes out from the
  side on the other tabs. What is needed seldom is behind the three dots.
- **There is always a way on and a way back.** The names at the top lead back to where the person
  came from. After something is sent, the page says what happens now and leads to the next thing
  that waits for them. What was sent doesn't count as waiting any more, although the factory
  needs about a minute to pick it up. If it refuses, or a second person has to approve too, the
  page asks again: with the factory's answer at the top, and with every choice still there.
- **Nobody waits on the way.** GitHub needs a second or two for each request. So the app reads what
  waits for a person before they open it. Where something still has to be read, its name and its
  tabs are there first, and grey shapes keep the place of the rest.
- **A run is read as phases,** cut at the gates: Scope, Design, Build, Release, Docs. A box at the
  end of a phase is the gate where you decide. The phase names come from the gate numbers, so a
  short route shows only its own.
- **Each thing is listed once.** Today has one row for each open run: what it is, how far it got,
  and one button that leads straight to what has to be done.
- **One thing at a time.** Questions and gates go the same way: one thing on the screen, a
  suggestion that is already chosen, and one button that goes on. The list beside it shows where
  you are and leads anywhere. Number keys choose, and Enter goes on (Ctrl+Enter while somebody
  writes). The last page shows every choice, and only there it is sent. The choices are kept on
  the device until the run goes on.
- **No long list stands above what is asked.** The numbers, the assumptions and the documents are
  behind **Look something up**, which opens over the page.
- **In a review, what needs a person's judgement comes first,** then the numbers, the known faults
  and the small rules by theme. A person changes only what is wrong. Nothing is left out: a point
  that fits nowhere still gets a place. Two reports of one fault are one entry, with the words of
  both. What a person knew at the last approval is folded away.
- **Approving without a look at the review asks once more.**
- **A document gets the page.** The list beside it can be closed, and a button gives the text the
  whole screen. Its contents stand beside it only where the text still has enough room. Each
  document has a name in plain words (`title_of` in `src/factory/web/views.py`), never the name of
  its file.
- **Movement shows where something went,** such as the next step coming from the right. It is
  short, it is made with CSS alone, and it is off for people who asked their device for less.
- **By product** is the one other view: one line for each app with what needs you, its open faults,
  its finished changes and what it cost.
- **It works on a phone,** in a low window and in dark colours. Nothing scrolls sideways except
  wide tables.
- **Plain words,** and no colour that carries a meaning by itself: each phase also says in words
  whether it is done, under way or waiting.

## Where

- `web/src/components/` has what is shared. `Shell` is the frame, with `Nav`, `Crumbs` and
  `places.ts` (the pages of the menu). `Tabs`, `Card`, `Band`, `Sheet` (what comes out from the
  side), `Track` and `phases` are used on most pages. `Icon` has all pictures, so that no package is
  needed for them.
- `web/src/features/` has a folder for each page. `flow/` is the way through several things, one at
  a time. `questions/` and `review/` are made with it, and `run/` is the page of a request.
- `web/src/router.ts` has every address. Old addresses keep working.
- `src/factory/review.py` sorts what a gate shows.
- The built files in `src/factory/web/static` are kept in the repository: run `npm run build` in
  `web/` after a change.

To look at the screens with made-up runs: `python -m factory.web --demo`. The "Screens" workflow
opens every page and window in Chrome's engine, in four sizes, and looks for faults
(`tests/screens/check_screens.py`). After a merge it does the same in the engines of Firefox and
Safari. It knows some of the rules above too (`tests/screens/rules.js`): nothing lies over a
button, a second click on the same spot undoes the first, no line ends while the next word still
fits, and there is no empty strip at the left.
