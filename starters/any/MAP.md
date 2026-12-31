# Product today

Product is new. Its repository has no project yet: the factory writes the first one, in the language and form that the request and the design need, and a person merges it.

## What it does

Nothing yet.

## How it is built

Read the repository's README, which the first project rewrites. The layout is always the same: code in `src/`, unit tests in `tests/unit/`, tests of the requirements in `tests/acceptance/`.

## How it goes online

A product with a server is put on AWS as one container: its `Dockerfile` starts it on port 8080, as a user that is not the administrator, and `GET /health` answers 200. No database and no file storage are provided. The files in `infra/` and the release steps are the factory's.

## How a new feature is added

1. Put the code in `src/`, following what is there.
2. Keep rules and working-out apart from input and output, with their own tests.

Don't add packages. If the feature can't be built without one, say so.

## Where tests go

- Tests of the requirements: `tests/acceptance/`.
- Unit tests: `tests/unit/`.

Run them from the app's folder:

```
bash scripts/set-up.sh
bash scripts/test.sh
```
