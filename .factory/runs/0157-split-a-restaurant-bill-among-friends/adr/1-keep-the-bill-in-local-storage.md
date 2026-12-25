# 1. Keep the bill as one text in the browser's local storage

Status: proposed

## Context
The bill must stay on the phone until it is cleared (REQ-13), and nothing may be sent to a server (REQ-15). A tab that is behind must notice that another tab saved or cleared the bill, and must not bring old data back (REQ-13.d, REQ-14.c). There is one bill with at most 20 people and 100 dishes, which is some 10 to 20 KB of text. This decides where people's data lives. Changing it later means moving bills on phones that we can't reach.

## Decision
The whole bill is one JSON text under one key in local storage. "Clear" removes the key. Each tab remembers the text that it last read or wrote. Before each change it reads the text again. If it's different, the tab takes over the saved bill, or the empty one, and drops its own change.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Local storage, one text (chosen) | US$ 0 | Two tabs that save in the same few milliseconds could overwrite each other | Chosen: least code, and one person can't use two tabs that fast |
| IndexedDB, the browser's small database | US$ 0 | More code, and every step has to wait for an answer | Its transactions would also protect tabs in the same millisecond, and it holds far more data. We need neither |
| Cookie | US$ 0 | The browser sends it to CloudFront with each request, and 4 KB is too small | Breaks REQ-15 |

## Consequences
- Good: a save is complete or doesn't happen, so a half-saved bill can't occur.
- Good: comparing the text needs no version number, and a cleared bill leaves nothing behind.
- Bad: the browser may delete the data itself, for example in a private window or in Safari after about 7 days of use without a visit. IndexedDB has the same limit.
- Bad: there is no backup and no way to move a bill to another phone or web address.
- Bad: the check for other tabs works only if every change goes through the bill store.
