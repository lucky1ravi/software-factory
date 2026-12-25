# Test plan: To-do list

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `[REQ-1.a] a task without a date is listed as not done, with no date` | fails: the page has no Title field |
| REQ-1.b | `[REQ-1.b] a date in the past is accepted and listed` | fails: the page has no add form |
| REQ-1.c | `[REQ-1.c] an empty title is refused with a message` | fails: the page has no add form |
| REQ-1.d | `[REQ-1.d] 201 characters are refused, and the typed text stays` | fails: the page has no add form |
| REQ-2.a | `[REQ-2.a] an open task marked done shows as done` | fails: saved tasks are not listed |
| REQ-2.b | `[REQ-2.b] a done task marked not done is open again with the same title and date` | fails: saved tasks are not listed |
| REQ-3.a | `[REQ-3.a] a new title and date are listed, and a done task stays done` | fails: there is no Change button |
| REQ-3.b | `[REQ-3.b] an emptied title is not saved, and the page says a title is needed` | fails: there is no Change button |
| REQ-3.c | `[REQ-3.c] a cancelled change leaves the task as it was` | fails: there is no Change button |
| REQ-4.a | `[REQ-4.a] a confirmed delete removes the task from every view, also after a reload` | fails: there is no Delete button |
| REQ-4.b | `[REQ-4.b] a cancelled delete leaves the task unchanged` | fails: there is no Delete button |
| REQ-5.a | `[REQ-5.a] Open and Done show only their own tasks, and All shows both` | fails: there are no views |
| REQ-5.b | `[REQ-5.b] an empty Done view says there are no tasks to show` | fails: there is no Done view |
| REQ-5.c | `[REQ-5.c] a task marked done in the Open view leaves it and appears under Done` | fails: there are no views |
| REQ-6.a | `[REQ-6.a] every view shows 3 open` | fails: there are no views and no count |
| REQ-6.b | `[REQ-6.b] marking the only open task done shows 0 open` | fails: no count is shown |
| REQ-7.a | `[REQ-7.a] an open task due yesterday is marked as past due` | fails: saved tasks are not listed |
| REQ-7.b | `[REQ-7.b] a task due today, one without a date and a done old one are not marked` | fails: saved tasks are not listed |
| REQ-7.c | `[REQ-7.c] the mark goes when the task is done or its date moves to today` | fails: saved tasks are not listed |
| REQ-7.d | `[REQ-7.d] after the date changes, returning to the page marks the task` | fails: saved tasks are not listed |
| REQ-8.a | `[REQ-8.a] the order is yesterday, tomorrow, no date` | fails: nothing is listed |
| REQ-8.b | `[REQ-8.b] changing the older of two tasks with one date does not move it up` | fails: there is no Change button |
| REQ-9.a | `[REQ-9.a] titles, dates and done state are there after the page is closed and opened` | fails: the page has no add form |
| REQ-9.b | `[REQ-9.b] a task added in each of two tabs: both are listed after a reload` | fails: the page has no add form |
| REQ-9.c | `[REQ-9.c] another browser does not show this browser's tasks` | fails: the page has no add form |
| REQ-9.d | `[REQ-9.d] renamed in one tab and then in the other: the later title wins` | fails: there is no Change button |
| REQ-9.e | `[REQ-9.e] deleted in one tab, then changed in the other: it stays deleted` | fails: there is no Change button |
| REQ-10.a | `[REQ-10.a] with full storage, adding says it was not saved and keeps the typed text` | fails: the page has no add form |
| REQ-10.b | `[REQ-10.b] with blocked storage, the message shows and title and date stay in the form` | fails: the page has no add form |
| REQ-10.c | `[REQ-10.c] tasks that can't be read: the page says so and leaves the data` | fails: the page says nothing about it |
| REQ-10.d | `[REQ-10.d] tasks that can't be read: adding is refused and the data stays` | fails: the page has no add form |
| REQ-11.a | `[REQ-11.a] adding, changing, marking, filtering and deleting make no network request` | fails: the actions don't exist |
| REQ-11.a | `[REQ-11.a] the page's HTML loads nothing from another address` | passes: this must stay |
| REQ-11.b | `[REQ-11.b] a new browser can use the list at once, without signing in` | fails: there is no list to use |
| REQ-12.b | `[REQ-12.b] a task added after the connection is lost is saved` | fails: the page has no add form |
| REQ-13.c | `[REQ-13.c] add, change, mark, filter and delete all work with a mouse` | fails: the page has no add form |
| REQ-14.a | `[REQ-14.a] add, change, mark, filter and delete can all be done by keyboard` | fails: there is no field to reach |
| REQ-14.b | `[REQ-14.b] after cancelling the delete question, the keyboard is still on that task` | fails: there is no Delete button |
| REQ-15.a | `[REQ-15.a] the heading and the browser tab read "To-do list"` | fails: the page is named "Todo list" |
| REQ-15.b | `[REQ-15.b] a refused title and a failed save are told in English` | fails: the page has no add form |
| REQ-16.a | `[REQ-16.a] 999 saved tasks and one added: all 1,000 are listed after a reload` | fails: the page has no add form |

## Not tested
- REQ-12.a: opening the real web address. A person checks it after the release.
- REQ-13.a: use by touch at 360 pixels without sideways scrolling. The test environment has no layout. A person checks it on a phone, or a browser test does.
- REQ-13.b: a 200-character title on a 360-pixel screen. No layout here either. A person checks it.
- REQ-16.b: each action within 1 second. A time limit here would depend on the machine. The design's browser test with a slowed processor, or a person, checks it.
- REQ-11.a, in part: requests made by the built page in a real browser, and CloudFront's security header. A person checks them in the browser's network view.
- REQ-14.a, in part: that the focus frame can be seen. A person checks it.
- All saving and reading: the tests use an in-memory stand-in for IndexedDB (`src/acceptance/support/fakeIndexedDB.ts`), with the database, store and columns of 05-data-model.md and no working indexes or key ranges. A real browser, with really full or blocked storage, is checked by a person.
- The tests find fields, buttons and list rows by the names on the approved screens (for example "Title", "Add task", "Change Pay rent", "Mark done: Pay rent", one `li` for each task).
