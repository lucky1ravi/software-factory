# The command `setup` creates the two admins and six sample users

## Why
T-009: there was no setup command (REQ-29, REQ-20.c). Started with `setup`, the app simply kept running.

## Plan
1. Start the app with its port closed when the argument is `setup`, then end.
2. Read `SETUP_PASSWORDS` as plain text and check all eight entries.
3. In one transaction with a database lock, create company, users and log entries, unless a company exists.
4. Test the refused values.

## What changed
| File | Change |
| --- | --- |
| `backend/.../Application.java` | `setup` argument: run `SampleUsers`, exit 0, or 1 when refused. A normal start is as before. |
| `backend/.../setup/SampleUsers.java` (new) | The fixed list, the password checks and the creation, logged as System. |
| `backend/src/test/.../setup/SetupRefusedTest.java` (new) | Missing quotation mark, password in place of an email, same password twice. |

`SETUP_PASSWORDS` needs these names, each at `@example.com`: `helen.okafor`, `daniel.reyes` (admins), `lena.fischer`, `nadia.kowalski`, `hannah.cohen` (recruiters), `fatima.elamrani`, `marco.silva`, `owen.price` (delivery managers; Owen is deactivated). The company is `FIRST_COMPANY`, or "Wissen" if that is empty.

## How it was tested
- Backend, all tests: 126 run, 121 pass, **5 errors**, all in `PasswordResetTest`. Its mocking library (Mockito) can't attach to Java inside my box. The same 5 fail the same way without my change, so they are not checked here.
- `Req29SetupTest`, `Req20SecretsTest` and the new `SetupRefusedTest` pass.
- Frontend: 39 of 39 pass. The command still exits 1 because of an empty `package.json` placeholder above `app/`, outside the app.
- Two of my read commands were denied by the box's read rule (one listed `~/.m2`, one was a search of the prototype and `pom.xml`). Neither was needed for the result.

## Risk
- If `FIRST_ADMIN_EMAIL` stays set on AWS, a normal start creates a user first, and setup then changes nothing and says so. The task list's before-release steps cover this.
- The setup task and secret in `infra/` are not built: they are a person's step before release.

## What I noticed
Nothing.
