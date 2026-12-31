# Architecture: Club things

## In short
Three pages in the app that exists. Everything stays in this browser. No server, no new package.

## Parts
| Part | What it does |
| --- | --- |
| `frontend/src/features/things/` | The list, one thing with its loans, and the forms |
| `frontend/src/features/loans/` | All loans |

## Addresses
| Page | Address after the # |
| --- | --- |
| Things | `/` |
| One thing | `/things/<id>` |
| Loans | `/loans` |

## Decisions
- The state of a thing (in, lent, late) is worked out from its loans, never saved.
- Days are the calendar days of the keeper's computer, saved as `2026-03-28`.
