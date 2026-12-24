# Loan Calculator today

Loan Calculator is new. It was made from the factory's page-only starter kit and has a first, empty page. None of its own features exist yet.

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
