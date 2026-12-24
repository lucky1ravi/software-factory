# To-do list

## Goal
One person gets a simple to-do list on one web page, to keep track of their own tasks and due dates. It needs no server and no sign-in, and sends nothing anywhere.

## What we know
- A task has a short title and an optional due date.
- Tasks can be added, marked done or not done, changed and deleted. Deleting asks first.
- The views are All, Open and Done, and the number of open tasks is shown.
- A task that is past its due date and not done is clearly marked.
- Tasks stay in the browser after it is closed and reopened.
- It works on a phone, on a computer and with the keyboard only.
- Only the person's own task titles and dates are kept.

## Decisions
1. The page is opened from a web address that only delivers the page. An internet connection is needed to open it. Each browser keeps its own list.
2. The page is in English and is named "To-do list".
3. Tasks live only in this browser. There is no backup or export in this version.
4. A title has 1 to 200 characters. Any due date is allowed, including a past one. The list holds at least 1,000 tasks.
5. A task is past due from the day after its due date, by the device's date. A task due today is not marked.
6. Tasks are listed by earliest due date first, then tasks without a date. Ties show the newest first.
7. If the browser can't save, a visible message says the change was not saved, and the list shows what is really saved.
