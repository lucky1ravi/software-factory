# You can add a task, and it is still there after a reload (T-001)

## Why
The app had only a welcome placeholder, named "Todo list".

## Plan
1. Task rules and a task store (`load`, `add`) in `features/tasks/`.
2. The page: heading, add form and list, in place of the placeholder.
3. The prototype's styles as plain CSS, the icon as a `data:` address.
4. Unit tests, then all tests.

## What changed
| File | Change |
| --- | --- |
| `features/tasks/` (new) | Rules, IndexedDB store, add form, page, unit tests |
| `App.tsx`, `index.html`, `index.css` | New page, name "To-do list", prototype styles instead of Tailwind |
| `ErrorBoundary.tsx` | Uses the `alert` style, as the Tailwind classes are gone |
| `features/welcome/`, `public/favicon.svg` | Removed, **including `Welcome.test.tsx`**; its heading check is now in `tasks.test.tsx` |

## How it was tested
- `npm --prefix frontend test`: 3 files, 11 tests pass (REQ-12.b, REQ-16.a and 9 new unit tests in `tasks.test.tsx`).
- `npm --prefix frontend run build`: passes, with one script file (70 KB compressed) and one style file.
- Not checked: a real browser, including the wrapping of a 200-character title at 360 pixels (REQ-13.b). A person checks that.
- The final comparison with a copy of the old code was blocked by the sandbox's permissions.

## Risk
Low. The tests use a stand-in for IndexedDB, so try adding and reloading in a real browser.

## What I noticed
- Until later tasks: the list is in the order added (T-003), a double click on "Add task" can add twice (T-008), and a failed save or unreadable list has only a basic message (T-007).
- `app/README.md` still says "Todo list". The Tailwind packages are now unused.
- Before any release, a person still has to do the steps at the top of `08-tasks.yaml`.
