# Design: To-do list

## In short
We build one web page that does everything inside the browser. The tasks are kept in the browser's own database (IndexedDB), so there is no server, no sign-in and no database of ours. The page's files lie in S3 in Mumbai and are delivered by CloudFront, for about US$0.01 a month. What could go wrong most easily: the tasks exist only in one browser and at one web address, so clearing the browser's data or moving the page to another address loses sight of them.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| The page | React with TypeScript, built with Vite | Our standard |
| Look | The style sheet of the approved prototype, as a plain CSS file | It exists and is approved. Rewriting it in Tailwind adds a tool and work, and no requirement needs it |
| Keeping tasks | IndexedDB, part of every browser, used without a library | No server is allowed ([adr/1](adr/1-keep-tasks-in-indexeddb.md)) |
| Delivering the page | S3 behind CloudFront, Mumbai | Our standard |
| Setting up and releasing | Terraform and GitHub Actions | Our standard |
| Tests | Playwright, in Chromium, Firefox and WebKit | Our standard, and it covers all the checks here |

The developer takes the current stable versions from the official package pages and fixes them in the lock file. This design names no version, because none was checked.

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| Page (`App` and its components) | Not there | Shows the approved screens. Holds only the last list read, the chosen view, the open form or question, the message and today's date. The prototype's dark "Sample data" bar is not built |
| Task rules | Not there | Plain functions: check a title, sort, filter, count open tasks, decide "past due", show a date |
| Task store | Not there | The only part that touches IndexedDB: `load`, `add`, `edit`, `setDone`, `remove`. Each gives back the saved list, or the reason why it failed |
| S3 bucket and CloudFront | Not there | Deliver the built files over HTTPS. The bucket is private and only CloudFront can read it |
| GitHub Actions | Not there | Builds, tests and releases |

**How the task store works**
- It opens the database for each call and closes it afterwards. So a connection that the phone cut in the background does no harm.
- All calls run one after another, so an older answer never replaces a newer list.
- A change is one read-and-write transaction: read all tasks and check that they are readable, make the change, read the list again. The page shows the new list only when the transaction is **complete**. Anything else counts as not saved.
- `edit` writes only title and due date. `setDone` writes the wanted state (done or not done) and doesn't flip what it finds. Both first look whether the task still exists.

**What the page does when a call fails**
| Situation | What the person sees |
| --- | --- |
| Storage full, or the change fails for another reason | "The change was not saved: …", in the prototype's words. The saved list is read again and shown. If that fails too, the last list stays. Typed text stays in the form |
| Storage blocked when the page opens (IndexedDB is missing, or refuses with `SecurityError`) | The prototype's screen "Saved tasks can't be read". A try to change something says "The change was not saved: … The browser's storage is full or blocked." The sentence about the list is left out, because no list is shown |
| Saved tasks can't be read when the page opens (any other failure, or one damaged task) | The same screen. A try to change something says "Change refused: …", in the prototype's words. Nothing is written until a reload reads the tasks well |
| The task was deleted in another tab | "The change was not saved: this task was deleted in another tab." The task leaves the list. Deleting it again gives no message |

**Release**
- Build and test jobs have no access to AWS. They run the page on the build machine, with a fresh browser each time.
- Only the release job, on the main branch and with a person's approval, gets a short-lived AWS login for this one bucket and this CloudFront distribution.
- The script and style files, which have a new name in each version, are uploaded first and `index.html` last. Old files stay. `index.html` is sent with `Cache-Control: no-cache`, the others may be cached for a year.
- To go back, release the earlier version again.

## Main flow
```mermaid
sequenceDiagram
  actor Person
  participant CloudFront
  participant Page
  participant Database as Browser database
  Person->>CloudFront: Open the web address
  CloudFront-->>Page: The page's files, once
  Page->>Database: Read all tasks
  Database-->>Page: Tasks
  Person->>Page: Add "Pay rent"
  Page->>Page: Remove outer spaces, check 1 to 200 characters
  Page->>Database: One transaction: read, check, add, read again
  alt Complete
    Database-->>Page: The saved list
    Page-->>Person: "Pay rent" is in the list, the form is empty
  else Failed
    Database-->>Page: Nothing was saved
    Page-->>Person: "The change was not saved", the typed text stays
  end
```

## API
None

## Easy to get wrong
- **Saved only when complete:** a full storage can show up only at the end of a transaction. Never update the list, empty a form or close it when only the single write has succeeded.
- **Damaged data stays untouched:** no code deletes or re-creates the database or repairs a task. The database is set up only where none exists.
- **Two tabs:** a change never writes the page's old copy of the list. It works on the one task, as saved at that moment. A deleted task is not written again.
- **Coming back to the page:** `visibilitychange` alone misses two windows side by side. Listen to `visibilitychange`, `focus` and `pageshow`, then read the tasks again and renew today's date. Typed text and the keyboard's place stay.
- **Date changes while the page is open:** every click and key press also renews today's date, including choosing a view or cancelling.
- **Dates are text, `YYYY-MM-DD`:** build today's date from the device's local year, month and day. `toISOString` gives the wrong day in India in the early morning.
- **Unusual years:** tasks without a date are sorted last by a separate rule, not by a made-up date like the prototype's "9999". Browsers can give years of 5 or 6 digits: the longer text is the later date. The "Due …" text must also work for years below 100 and above 9999.
- **Half-typed date:** the browser reports it as empty (`validity.badInput`). Refuse with "The due date is not complete. Fill it in or clear it.", so the date doesn't vanish silently.
- **Double click and held key:** "Add task" and "Save" ignore a second try while the first is running. The round button ignores the second click of a double click, and all buttons ignore a repeating Enter. Otherwise the next task, which moves up, is changed too.
- **Title length:** count as the prototype does (`[...title].length`), after removing outer spaces. Set no `maxlength`, because it would cut the typed text.
- **Keyboard:** after each action the focus goes where the prototype puts it, and only after the new list is drawn. Typed text lives in the form's own part, so a key press doesn't redraw 1,000 rows.
- **No request after loading:** one script file, no parts loaded later, system fonts, and the icon written into `index.html`. CloudFront sends a `Content-Security-Policy` that allows only the page's own script and style and `data:` images, with `connect-src`, `form-action`, `base-uri` and `frame-ancestors` set to `'none'`. HTTP is redirected to HTTPS, also because the browser keeps a separate list for each.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Each action with 1,000 tasks | Result visible within 1 second | Playwright in Chromium with the processor slowed down 4 times: add, change, mark, filter, delete |
| Opening the page with 1,000 tasks | List visible within 3 seconds on a normal mobile connection | Playwright in Chromium with a slowed connection |
| Size of the files for a first visit | At most 100 KB compressed | Checked in the build |
| Time the address may be down | At most 4 hours a month. A page that is already open goes on working | Open the page and add a task with the network switched off |
| Loss of saved tasks through our releases | None | Save tasks with the earlier version, open the new one, compare. From the second release on |

**How to test the hard cases**
- Full storage: let write transactions fail with `QuotaExceededError`. Blocked storage: let opening fail with `SecurityError`. Damaged data: put a task without a title into the test browser's database.
- Changing date: use Playwright's clock.
- By hand before going live: a real iPhone and a real Android phone, and once with site data really blocked in the browser. None of this has been tried yet.

## What I assumed
- One person per browser, up to about 1,000 tasks, and about 1,000 openings of the page a month in all.
- The current and previous main versions of Chrome, Edge, Firefox and Safari.
- No domain name was asked for, so the page uses the address that CloudFront gives it ([adr/2](adr/2-use-the-cloudfront-address.md)). If you want your own name, say so **before** the first use.
- Anyone who knows the address can open the page, but sees only the list of their own browser.
- After the first task in an empty list, the page asks the browser to keep the data even when space is short (`navigator.storage.persist()`). Firefox may show its own question about this. A "no" changes nothing else.
- As far as I know, Safari may delete a page's data after 7 days of using Safari without using that page. No page can surely prevent this without a server. I couldn't check it here.
- If a browser with full storage still manages to save a change, such as a deletion, that change counts as saved and no message is shown.
- The browser's own date picker shows the browser's language. All text of the page is in English.
- CloudFront has to see the visitor's internet address to deliver the page. We keep no access logs and set no cookies.
- An AWS account, a GitHub repository and a place for Terraform's state exist already.

## Not needed now
- A server, a database of ours or sign-in: the requirements exclude them.
- Live updates between tabs: the other tab may show changes after a reload, and here already does when the person returns to it.
- Showing the list in pieces: 1,000 rows can be drawn at once. The target above checks it.
- A hosted test copy: tests run on the build machine, and there is no shared data to protect.
- Alarms and usage statistics: there is no server to watch, and nothing may be sent.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | `add` after the title check. A refused title stays in the form with the reason |
| REQ-2 | `setDone` writes the wanted state and leaves title and date alone |
| REQ-3 | `edit` writes title and date only. Cancel closes the form without a call |
| REQ-4 | The prototype's question first, then `remove`. Cancel makes no call |
| REQ-5 | The page filters the list it holds. It starts on All and says when a view is empty |
| REQ-6 | Counted from the whole list, not from the chosen view |
| REQ-7 | Due date compared with the device's local date, renewed on return and on every click or key press. The mark has a symbol and words |
| REQ-8 | One sort rule for all views: date, then the higher number of the task first. The number never changes |
| REQ-9 | One record per task in IndexedDB, and each change in its own transaction on the saved state (adr/1) |
| REQ-10 | The list shows only completed transactions. Each failure has its message, see "What the page does when a call fails" |
| REQ-11 | No server. All files come from one address at loading, and the security policy blocks other requests |
| REQ-12 | S3 behind CloudFront. Saving needs no connection |
| REQ-13 | The prototype's layout and styles, tested at 360 pixels by touch and on a computer with a mouse |
| REQ-14 | Ordinary buttons and fields, a visible focus frame and the prototype's focus rules. Escape cancels |
| REQ-15 | Heading and tab title "To-do list", and all messages written in English in the page |
| REQ-16 | 1,000 small records are read and drawn at once, tested against the 1 second target |
