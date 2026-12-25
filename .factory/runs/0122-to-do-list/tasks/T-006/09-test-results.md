# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 71 of 71 passed
- Tests that the Builder never saw: 2 of 2 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-04-delete.test.tsx: [REQ-4.a] a confirmed delete removes the task from every view, also after a reload | passed |
| req-04-delete.test.tsx: [REQ-4.b] a cancelled delete leaves the task unchanged | passed |
| req-09-kept.test.tsx: [REQ-9.a] titles, dates and done state are there after the page is closed and opened | passed |
| req-09-kept.test.tsx: [REQ-9.b] a task added in each of two tabs: both are listed after a reload | passed |
| req-09-kept.test.tsx: [REQ-9.c] another browser does not show this browser's tasks | passed |
| req-09-kept.test.tsx: [REQ-9.e] deleted in one tab, then changed in the other: it stays deleted | passed |
| req-09-kept.test.tsx: [REQ-9.d] renamed in one tab and then in the other: the later title wins | passed |
| req-11-nothing-sent.test.tsx: [REQ-11.a] adding, changing, marking, filtering and deleting make no network request | passed |
| req-11-nothing-sent.test.tsx: [REQ-11.a] the page's HTML loads nothing from another address | passed |
| req-11-nothing-sent.test.tsx: [REQ-11.b] a new browser can use the list at once, without signing in | passed |
| req-13-mouse.test.tsx: [REQ-13.c] add, change, mark, filter and delete all work with a mouse | passed |

## Failed tests

None
