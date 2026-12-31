# Product today

Product is new. It was made from the factory's page-only starter kit and has a first, empty page. None of its own features exist yet.

## People

- **Visitor:** anyone who opens the page. There is no sign-in.

## What it does

Nothing yet.

## How it is built

- **One web page:** React, TypeScript, Vite and Tailwind, in `frontend/`. One folder per feature in `src/features/`.
- **No server and no database.** Nothing a person types leaves their browser. A feature that would need to keep or send it isn't possible here: say so.
- **Safety headers:** the page may load and send only its own things. No outside fonts, scripts or trackers, and no inline scripts or styles.
- **Test results:** all go to `reports/`.
- **AWS:** a private S3 bucket behind CloudFront, in `infra/` (Terraform). A person starts every release. A change there can change what the product costs, so say so.

## How a new feature is added

1. Make a folder in `src/features/`, and show it from `App.tsx`. A second page goes into `PLACES` there, and the menu appears by itself. `usePlace` says which page the address names, and `under` in a place keeps its menu item marked on the pages below it.
2. Keep the working-out apart from the screen, in plain functions with their own tests.
3. Build the screens from `src/kit/`, the same parts as in the prototype and in products with a server:
   - `ListTable` for every list: search, views, filters, sorting and pages.
   - `FormPanel` to add or change something. It checks the fields, and asks before typed text is lost. A text that is longer than its `most` is refused with a reason, never cut.
   - `Confirm` before something that can't easily be taken back, and `useKit().tell` to say that something worked, with "Undo" where that is possible.
   - `Card` (with `flush` around a list), `Head` (with the `path` above the page, and a badge `after` the title), `Empty`, `Note`, `Badge` and `Action` for the rest, `ago` and `moment` for times.
   - `Stat` for a key figure, `Chart` for bars or lines, `Split` for shares of a whole and `Meter` for how much of something is used (`figures.tsx`). Never draw one yourself.
   - `Tabs` for the parts of one page and `Sections` for settings, each part with its own address. `Rows` with `Toggle` for what is on or off, `Pick` for one of a few, `Offer` for a plan with its price (`sections.tsx`), `Facts` and `Todo` (`parts.tsx`).
   - `Finder` in the `find` of `Frame`, only if the prototype has a search over everything.
   - The menu comes from `places`. Pages that belong together have the same `group`, `count` says how many wait there, and `phone` marks the three to five main pages at the bottom of a phone. They are in `App.tsx`. `Site` is the frame of a website for visitors instead, with its menu at the top and a foot.
   - `useKept` for whatever stays in the browser. Show its `problem` on the page. Its `change` throws when the browser is full: `FormPanel`, `Confirm` and `Menu` tell the person, and any other button calls it inside `useKit().attempt`. Say "Saved" only after it.
   - Never change `kit.css`. What only this product needs goes in `index.css`, where its colours stand at the top. Its name and sign are in `src/product.tsx`. The factory took both from the approved prototype when it made the app.
4. Every field has a label, and every error says what to do, in words and not by colour alone.

Don't add packages. If the feature can't be built without one, say so.

## Where tests go

- A person's way through the page and accessibility: `e2e/`, run by the app's own pipeline on every pull request.
- Acceptance tests: `frontend/src/acceptance/*.test.ts` or `*.test.tsx`.
- Unit tests: `*.test.ts` and `*.test.tsx` next to the code.

The tests need no network. Run them from the app's folder:

```
npm --prefix frontend test
```
