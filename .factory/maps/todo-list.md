# Todo list today

One person's to-do list on one web page, kept in their own browser.

## People

- **Visitor:** anyone who opens the page. There is no sign-in.

## What it does

- **Add a task:** a title and, if wanted, a due date. A title is needed, without its outer spaces, and has at most 200 characters. A half-typed date is refused, not dropped.
- **List:** earliest due date first, tasks without a date last, then the newest first. Each task shows its date in words, "(today)" for today and "Past due" for an open task whose date has passed.
- **Views:** All, Open and Done. A count shows how many tasks are open.
- **Change a task:** its title and due date, in the row itself. Escape cancels. The same rules as for adding.
- **Mark done or not done:** one button on each task.
- **Delete:** asks first, with the keyboard on Cancel. A press in the first half second, or the second click of a double click, never deletes. A deleted task can't be brought back.
- **Several tabs:** the list is read again when the tab is shown again. A change to a task that another tab deleted is refused with a message.
- **When saving fails** (storage full or blocked, or saved data that can't be read): a message says so, the list shows what is really saved, and nothing saved is deleted or repaired.
- **Not there:** no sign-in, no sharing between devices, no search, no reminders, no export and no undo.

## The data it keeps

- In the browser's IndexedDB: database `todo-list`, version 1, store `tasks`. Each task has `id` (number, made by the browser), `title` (text), `due` (`YYYY-MM-DD` or empty; the year can have more than 4 digits) and `done` (yes or no).
- A saved task that breaks these rules makes the whole list unreadable. So a new field or a new version of the database must still read the tasks that people already have.
- Only `features/tasks/store.ts` touches the database, and `rules.ts` holds the rules.

## How it is built

- **One web page:** React, TypeScript, Vite and Tailwind, in `frontend/`. One folder per feature in `src/features/`.
- **No server and no database.** Nothing a person types leaves their browser. A feature that would need to keep or send it isn't possible here: say so.
- **Safety headers:** the page may load and send only its own things. No outside fonts, scripts or trackers, and no inline scripts or styles.
- **Test results:** all go to `reports/`.
- **AWS:** a private S3 bucket behind CloudFront, in `infra/` (Terraform). A person starts every release. A change there can change what the product costs, so say so.

## How a new feature is added

1. Make a folder in `src/features/`, and show it from `App.tsx`.
2. Keep the working-out apart from the screen, in plain functions with their own tests.
3. Every field has a label, and every error says what to do, in words and not by colour alone.

Don't add packages. If the feature can't be built without one, say so.

## Where tests go

- A person's way through the page and accessibility: `e2e/`, run by the app's own pipeline on every pull request.
- Acceptance tests: `frontend/src/acceptance/*.test.ts` or `*.test.tsx`.
- Unit tests: `*.test.ts` and `*.test.tsx` next to the code.

The tests need no network. Run them from the app's folder:

```
npm --prefix frontend test
```
