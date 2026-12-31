# Product today

Product is new. It was made from the factory's starter kit, and has sign-in and team management, but none of its own features yet.

## People

- **Admin:** adds people to their company, switches them off and reads the history of changes.
- **Member:** signs in. Features come with their own roles.

Each person belongs to one company. A company never sees another company's data.

## What it does

- **Sign-in:** email and password, a new password at the first sign-in, and a six-digit code from an authenticator app. Five wrong tries lock the account for 15 minutes. A session ends after 30 minutes without use. Ten recovery codes, shown once, stand in for a lost phone. When they are set up: a forgotten password is reset by a link in an email, and people can sign in through their company's login (accounts are still added by an admin).
- **Team:** admins add people with a temporary password, change their name and role, reset a person's sign-in, and switch people off and on. The list is searched, filtered and sorted by the server, page by page. At least one admin stays. A reset or switched-off person is out at once.
- **History:** who did what and when, with search, a period, and changes apart from sign-ins. Lines are only ever added.
- **Profile:** everyone changes their own name, photo and password, and signs out their other devices. A photo is drawn again as a small square, and only the own company sees it.
- **Notifications:** the bell and a page of their own. Admins hear of new and switched-off people, and a person hears of a new role or a reset sign-in.
- **Other apps:** can call this one with a secret key, under `/api/apps/` only. None can until a key is set.

## How it is built

- **Server:** Java 21 and Spring Boot, in `backend/`. Plain SQL with `JdbcClient`, no JPA. PostgreSQL, with the database changes in `backend/src/main/resources/db/migration/`.
- **Screens:** React, TypeScript and Tailwind, in `frontend/`. One folder per feature in `src/features/`. Data from the server goes through TanStack Query, and every call through `src/api/client.ts`.
- **Test results:** all go to `reports/`.
- **AWS:** the server setup is in `infra/` (Terraform), and a person starts every release. A change there can change what the product costs, so say so.

## How a new feature is added

Follow what the team feature does (`account/` and `features/team/`).

1. **A new migration** (the next free number, `V7__name.sql` or later). Every table of company data gets a `company_id`, row level security with the `own_company` policy, and only the grants that the app needs for `${appUser}`. Never change a migration that exists.
   - Add made-up rows for a new table to `backend/src/test/resources/db/sample/V7.sql` (the same number as the migration). `UpgradeTest` runs the migrations one at a time on a database with these rows, and fails when a later one can't run on them, or loses or alters one. A migration that means to do that says so in its file: `-- changes data: <table>`.
   - For a new screen with a list, add two or three made-up records to `e2e/tour-data.mjs`, through the app's own API. The person who approves sees pictures of every screen that the menu or a link leads to, with the first record of each list. Any other screen goes in `moreScreens` there. The scan for weak points behind sign-in finds the addresses that a screen reads by itself.
   - For a screen that you add or change, add or change its walk in `e2e/walks.mjs`: what a person does there, and what shows that it worked. The factory runs the walks on the started app. It also opens every screen and repeats every walk while the server's answers fail on purpose (`e2e/failures.mjs`): the page has to say so in everyday words, keep what was typed, and never look as if it had worked.
2. **All database work runs inside `CompanyScope`.** The company comes from who is signed in, never from the request.
3. **Every change of data adds a line to `History`,** in the same `CompanyScope`.
   Whoever has to know about it is told with `Notifications.tell`, in the same `CompanyScope`. The title says who did what, and `link` leads there.
4. **Who may call it** is set in `SecurityConfig`. What isn't named there is refused.
   A `POST` that adds, sends or pays something runs inside `Once`, as adding a person does: the same call sent again, by a double click or after a lost answer, does nothing twice and gets the first answer. The screens send the key by themselves. What leaves the app, such as an email or a payment, isn't undone with the database: do it after `Once`, and give the other side a key of its own.
5. **Errors** that a person may see are `AppException`. Input is checked with validation annotations on a record.
6. **Screens** get a route in `App.tsx` and a link in `Layout.tsx`. Build them from `src/kit/`, the same parts as in the prototype:
   - `DataTable` for every list. The server cuts it into pages (`PageOf`), because a list grows.
   - `FormPanel` to add or change something. It shows what the server refuses at the field, and asks before typed text is lost. A text that is longer than its `most` is refused with a reason, never cut, so give the same number as in the server's check.
   - `Confirm` before something that can't easily be taken back, and `useKit().tell` to say that something worked.
   - Something that two people may change at the same time has a `version`. The server refuses an old one with `ChangedMeanwhile`, and `FormPanel` lets the person choose. That needs its `onMine`, as in `PersonForms.tsx`: without it, every next try is refused again.
   - `Card` for a box, with `flush` around a list, `Head` for the top of a page, with the `path` above it and a badge `after` the title, `Person` with `photoAt(...)` wherever somebody is shown, `ago` and `moment` for times.
   - `OnePage` around the page of one thing, such as `/things/7`, and `Loaded` around any other part of a page with data of its own. Each loads, fails and is tried again without the rest. `HomePage.tsx` shows how, as long as it's there. Where neither fits, show `Waiting` while something loads, never an empty page.
   - Every page asks the server the way that `api/queries.ts` sets for all. Without internet the page says so, and after a change whose answer got lost, all lists look again by themselves. Never give one page a way of its own.
   - The page after signing in is the index route in `App.tsx`. `features/home/` only stands in for the product's own first page. When that one is built, it takes over, and the folder goes.
   - `Stat` for a key figure, `Chart` for bars or lines, `Split` for shares of a whole and `Meter` for how much of something is used (`figures.tsx`). Never draw one yourself. The server counts and adds up in the database, and never sends all entries for it.
   - `Tabs` for the parts of one page and `Sections` for settings, each part with its own address. `Rows` with `Toggle` for what is on or off, `Pick` for one of a few, `Offer` for a plan with its price (`sections.tsx`), `Facts` and `Todo` (`parts.tsx`).
   - `Finder` in the `find` of `Frame`, only if the prototype has a search over everything.
   - The menu comes from `places`. Pages that belong together have the same `group`, `count` says how many wait there, and `phone` marks the three to five main pages at the bottom of a phone. They are in `Layout.tsx`. `Site` is the frame of a website for visitors instead, with its menu at the top and a foot.
   - `components/Door.tsx` is the page before the sign-in. Its sentence says what this product does for people: write the product's own.
   - Never change `kit.css`. What only this product needs goes in `index.css`, where its colours stand at the top. Its name and sign are in `components/product.tsx`. The factory took both from the approved prototype when it made the app.
7. **A test that another company can't see or change the new data,** like `CompanySeparationTest`.
8. **A call that another app makes** goes under `/api/apps/`, in the package `apps` or the feature's own. The controller takes `@AuthenticationPrincipal CallingApp app`, works in `app.companyId()`, and writes to `History` with `app.actorId()`, naming the app in the subject. A person's sign-in doesn't reach these addresses, and a key reaches no others.
9. **A call to another app** goes through `PartnerApps.client("name")`, never a key or an address in the code. Test it with a stand-in for the other app, using the agreed example.

Don't add packages. If the feature can't be built without one, say so.

## Where tests go

- A person's way through the product, accessibility (WCAG 2.2 AA) and load: `e2e/`, run by the app's own pipeline on every pull request.
- Acceptance tests: `backend/src/test/java/com/wissen/product/acceptance/` (extend `ApiTest`) and `frontend/src/acceptance/`.
- Unit tests: next to the others in `backend/src/test/java/`, and `*.test.tsx` next to the screen.

The tests start their own PostgreSQL. They need no Docker and no network. Run them from the app's folder:

```
mvn -o -q -B -f backend/pom.xml test
npm --prefix frontend test
```
