# Product

A secure start for a web product: sign-in with a second factor, roles, companies kept apart by the database, and a history of changes. Spring Boot, React and PostgreSQL.

## Run it on your computer

You need Docker.

1. Copy `.env.example` to `.env` and fill it in.
2. `docker compose up --build`
3. Open http://localhost:8080 and sign in with the first admin's email and password. You choose a new password, scan a code with an authenticator app, and save the recovery codes.

Add a second admin soon: an admin can reset another person's sign-in, but not their own.

## Test it

```
mvn -f backend/pom.xml test          # needs Java 21; must not run as root
cd frontend && npm ci && npm test    # needs Node 22
```

The pipeline also starts the whole product and goes through it in a browser (`e2e/`), checks every screen on the way for accessibility (WCAG 2.2 AA, as far as a program can tell), and runs a small load test against the targets in `e2e/targets.json`. It then signs in to a new database and lets the ZAP scanner look, without attacking, at what a signed-in person is sent (`e2e/signed-in.mjs`). It finds the addresses in the code of the screens, and a person can add others in `scan_paths` there; a serious weak point fails the run. `e2e/tour.mjs` photographs every screen in the menu with made-up records (`e2e/tour-data.mjs`), so that a person sees a change before approving it. It then does what `e2e/walks.mjs` says a person does on each screen, and a walk that fails stops the change.

## Forgotten passwords and company sign-in

Both are off until you set them. The settings are at the end of `.env.example`.

- **Password by email.** Needs `PUBLIC_ADDRESS`, `MAIL_FROM` and a mail server with TLS. The link works once, for 30 minutes, and ends the person's open sessions. The second factor is still asked for.
- **Company sign-in** (OpenID Connect, such as Microsoft Entra ID, Google Workspace or Okta). An admin still adds each person first: a company login alone creates no account. Only addresses of `SSO_EMAIL_DOMAIN` can use it, and the product still asks for its own second factor. It needs `COOKIE_SAME_SITE=lax`, and the app won't start with half of the settings.
  - `SSO_TRUST_EMAIL=true` is for a login that doesn't say whether it checked the address, as Entra ID doesn't. Use it only with your own company's issuer address, never a shared one.
  - `SSO_TRUST_SECOND_FACTOR=true` skips the product's code. Use it only when the company login always asks for a second factor.
  - There is one company login for the whole product, so don't switch it on when several customer companies share it.

## Calls between apps

One app can call another with a secret key, under `/api/apps/` only. Make a key with `openssl rand -base64 32`, and give the same one to both.

```
# In the app that is called. It works on the data of the company of the person with this
# email, and its changes are in History under that person's name.
PRODUCT_APPS_CALLERS_ORDERS_KEY=
PRODUCT_APPS_CALLERS_ORDERS_EMAIL=          # empty: the first admin

# In the app that calls.
PRODUCT_APPS_PARTNERS_BILLING_URL=https://billing.example.com
PRODUCT_APPS_PARTNERS_BILLING_KEY=
```

`GET /api/apps/ping` with `Authorization: Bearer <key>` says whose key it is. To switch a link off, remove the key and start the app again. On AWS, keep keys in Secrets Manager and give them through `extra_secrets`.

## What is protected, and how

| Risk | What stops it |
| --- | --- |
| A stolen or guessed password | Second factor, 12 characters or more, a lock after five wrong tries, also when they all come at the same moment |
| A lost phone or a forgotten password | Ten recovery codes, each good once; only their hashes are kept. An admin can reset a person's sign-in. A password can also be reset by email, when that is set up. A reset, a new password and a new phone each end the person's sessions, and every sign-in that was only half done |
| One company reading another's data | Row level security in the database. The app's login can't get around it, and the app refuses to start with a login that could |
| A forged request from another site | Anti-forgery value, and cookies that stay on this site (`lax` with company sign-in) |
| A script planted in a page | Strict content security policy |
| Changing the record of who did what | The database refuses to change or delete history |
| An update that breaks or loses data | A test runs the database changes one at a time on a database with rows in it |
| Secrets in the code | All come from settings. There is no default password |

## Put it on AWS

`infra/` describes what the product needs there, and `.github/workflows/release.yml` releases it when a person asks. Read [`infra/README.md`](infra/README.md) first: it says what it costs each month.

## Before real users

- Serve it over HTTPS only, and leave `COOKIE_SECURE` at its default.
- Keep `APP_SECRET_KEY` and the passwords in a secrets store.
- Put a rate limit in front of it. The AWS setup in `infra/` has one.
- Try restoring a backup of the database.
- Have people test its security.

## Not there yet

Password reset by email and company sign-in have been tested only against stand-ins, not a real mail server or company login. If the only admin loses the phone and every recovery code, someone with access to the database has to help.
