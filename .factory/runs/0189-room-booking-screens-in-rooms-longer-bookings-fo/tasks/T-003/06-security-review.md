# Security review: only rooms with a screen (T-003)

## In short
The change is safe: I found no threat. It adds a tick box that hides rooms the page has already loaded, so it gives nobody more data or rights and adds no call, input to the server or storage. I read the code and did not run the tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/rooms/RoomsPage.tsx` | A tick box, a filter on the loaded rooms and a fixed "No rooms with a screen" text | None: only hides data the person already received, and shows no new text from users |

## Threats
None

## Agreed fixes
None

## Handled well
- The tick is only a state of `RoomsPage`; it is not written to the address or the browser's storage, and ticking starts no call to the server.
- The "No rooms with a screen" text is fixed, and after a failed load `found` is empty, so neither it nor any old room is shown.
