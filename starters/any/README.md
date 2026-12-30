# Product

A new repository for a product that no starter kit of the factory fits. The factory writes its first project, and a person merges it.

## The layout that the factory expects

| Path | What it holds |
| --- | --- |
| `src/` | the code |
| `tests/unit/` | unit tests |
| `tests/acceptance/` | tests of the requirements |
| `scripts/set-up.sh` | gets the packages |
| `scripts/test.sh` | runs all tests |
| `scripts/acceptance.sh` | runs the tests of the requirements |

Both test scripts write their reports as JUnit XML under `reports/`.

A product with a server can be put online: see `infra/README.md`.
