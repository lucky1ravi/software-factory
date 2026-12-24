# To-do list

## Goal
One person gets a simple to-do list on one web page, to keep track of their own tasks and due dates. It needs no server and no sign-in, and sends nothing anywhere.

## Users
- The person: the only user. Adds, changes, finishes, deletes and views their own tasks.

## Requirements

### REQ-1: Add a task
The person can add a task with a title of 1 to 200 characters and, if they want, a due date. Any due date is allowed, including a past one. A new task is not done.
- Source: 00-request.md, "I can add a task with a short title and, if I want, a due date."
- Source: 00-answers.md, "A title of 1 to 200 characters; any due date, including a past one"
- Suggested: spaces at the start and end of a title are removed, and a title of only spaces counts as empty
- Suggested: a refused task is not added, the page says why, and what was typed stays in the form
- Screen: yes
- REQ-1.a: Given an empty list, when the person adds "Pay rent" without a date, then "Pay rent" is listed as not done with no date.
- REQ-1.b: Given the add form, when the person enters a title and a date in the past and adds it, then the task is listed with that date.
- REQ-1.c: Given the add form, when the person tries to add an empty title or only spaces, then no task is added and the page says a title is needed.
- REQ-1.d: Given the add form, when the person tries to add a title of 201 characters, then no task is added, the page says the limit is 200, and the typed text stays.

### REQ-2: Mark a task done or not done
The person can mark an open task as done, and a done task as not done.
- Source: 00-request.md, "I can mark it done or not done"
- Screen: yes
- REQ-2.a: Given an open task, when the person marks it done, then it shows as done.
- REQ-2.b: Given a done task, when the person marks it not done, then it shows as open again with the same title and due date.

### REQ-3: Change a task
The person can change the title and the due date of a task.
- Source: 00-request.md, "change it"
- Suggested: the due date can also be added or removed, and the title rules of REQ-1 apply
- Suggested: the person can cancel a change, and the task then stays as it was
- Screen: yes
- REQ-3.a: Given a task, when the person changes its title and date and saves, then the list shows the new title and date, and the task stays done or not done as before.
- REQ-3.b: Given a task, when the person empties the title and tries to save, then the old task stays unchanged and the page says a title is needed.
- REQ-3.c: Given a task being changed, when the person cancels, then the task stays as it was.

### REQ-4: Delete a task
The person can delete a task, and the page asks for confirmation first.
- Source: 00-request.md, "delete it (ask me before deleting)"
- Suggested: a deleted task can't be brought back
- Screen: yes
- REQ-4.a: Given a task, when the person chooses to delete it and confirms, then it is gone from every view and stays gone after a reload.
- REQ-4.b: Given a task, when the person chooses to delete it and then cancels the question, then the task stays unchanged.

### REQ-5: Show All, Open or Done tasks
The person can choose to see all tasks, only open tasks or only done tasks.
- Source: 00-request.md, "I can show All, Open or Done tasks"
- Suggested: the page starts on All each time it is opened, and shows which view is chosen
- Suggested: a view with no tasks says that there are none
- Screen: yes
- REQ-5.a: Given one open and one done task, when the person chooses Open and then Done, then each view shows only its own task, and All shows both.
- REQ-5.b: Given no done tasks, when the person chooses Done, then the page says there are no tasks to show.
- REQ-5.c: Given the Open view, when the person marks a task done, then the task leaves this view and appears under Done.

### REQ-6: Show the number of open tasks
The page shows how many tasks are open, whichever view is chosen.
- Source: 00-request.md, "see how many are open"
- Screen: yes
- REQ-6.a: Given three open tasks and one done task, when the person looks at any of the three views, then the page shows 3 open.
- REQ-6.b: Given one open task, when the person marks it done, then the page shows 0 open.

### REQ-7: Mark tasks that are past due
A task that is not done is clearly marked from the day after its due date, by the device's date.
- Source: 00-request.md, "A task that is past its due date and not done is clearly marked."
- Source: 00-answers.md, "From the day after the due date, by the device's date; a task due today is not marked"
- Suggested: the mark includes words or a symbol, not colour alone
- Suggested: if the date changes while the page is open, the marks are brought up to date when the person returns to the page, after any action on it and on reload
- Screen: yes
- REQ-7.a: Given an open task due yesterday, when the person looks at the list, then it is marked as past due.
- REQ-7.b: Given an open task due today and one without a date, when the person looks at the list, then neither is marked.
- REQ-7.c: Given a marked task, when the person marks it done or moves its date to today or later, then the mark is gone.
- REQ-7.d: Given a page left open with an unmarked open task due today, when the date changes and the person returns to the page or does any action on it, then the task is marked as past due without a reload.

### REQ-8: List tasks in order of due date
In every view, tasks with a due date come first, earliest date first, followed by tasks without a date. Among tasks with the same date, or without a date, the newest comes first.
- Source: 00-answers.md, "Earliest due date first, then tasks without a date; ties with the newest first"
- Suggested: "newest" means added last, and changing a task or marking it does not make it newer
- Screen: yes
- REQ-8.a: Given tasks due tomorrow, due yesterday and without a date, when the person looks at the list, then the order is yesterday, tomorrow, no date.
- REQ-8.b: Given two tasks with the same due date, when the person changes the title of the older one, then the newer one is still listed first.

### REQ-9: Keep tasks in the browser
Tasks, with their titles, due dates and done state, are still there after the browser is closed and opened again. Each browser keeps its own list.
- Source: 00-request.md, "My tasks stay in this browser after I close and open it again."
- Source: 00-answers.md, "Each browser keeps its own separate list"
- Suggested: if the page is open in two tabs, a change to one task in one tab never wipes out a change to a different task made in the other, and for the same task the later change wins but a deleted task stays deleted; the other tab shows the result at the latest after a reload
- Screen: no
- REQ-9.a: Given saved tasks, when the person closes the browser and opens the page again, then all tasks show with the same titles, dates and done state.
- REQ-9.b: Given the page open in two tabs, when the person adds one task in each and reloads, then both tasks are listed.
- REQ-9.c: Given tasks saved in one browser, when the person opens the page in another browser, then that list does not show them.
- REQ-9.d: Given the same task shown in two tabs, when the person renames it in one, then renames it in the other and reloads both, then both show the later title.
- REQ-9.e: Given the same task shown in two tabs, when the person deletes it in one and then changes it in the other without reloading, then after a reload the task is in neither.

### REQ-10: Say when a change can't be saved
If the browser can't save, for example because its storage is full or blocked, a visible message says the change was not saved, and the list keeps showing what is really saved.
- Source: 00-answers.md, "A visible message says the change was not saved, and the list keeps showing what is really saved"
- Suggested: if the saved tasks can't be read, the page says so, refuses every change with a message and leaves the saved data untouched
- Screen: yes
- REQ-10.a: Given storage that is full, when the person adds, changes, marks or deletes a task, then a message says the change was not saved and the list shows the saved state.
- REQ-10.b: Given storage that is blocked, when the person tries to add a task, then the message is shown, the task is not in the list and the typed title and date stay in the form.
- REQ-10.c: Given saved tasks that can't be read, when the person opens the page, then the page says so and the saved data is left as it was.
- REQ-10.d: Given saved tasks that can't be read, when the person tries to add a task, then a message says the change is refused, no task is added and the saved data is left as it was.

### REQ-11: Send nothing anywhere
The page sends no task or other data about the person anywhere. It has no server of its own that receives data, and no sign-in.
- Source: 00-request.md, "Nothing is sent anywhere."
- Source: 00-request.md, "one web page with no server and no sign-in"
- Suggested: the page loads nothing from other addresses, such as analytics or fonts, and makes no network request after it has loaded
- Screen: no
- REQ-11.a: Given the web address, when the person opens the page and then adds, changes, marks, filters and deletes tasks, then nothing is loaded from any other address and no network request is made after the page has loaded.
- REQ-11.b: Given a browser that has never opened the page, when the person opens it, then the list can be used without signing in.

### REQ-12: Open the page from a web address
The person opens the page from a web address that only delivers the page. An internet connection is needed to open it.
- Source: 00-answers.md, "From a web address that only delivers the page; an internet connection is needed to open it"
- Screen: no
- REQ-12.a: Given an internet connection, when the person goes to the web address, then the to-do list opens.
- REQ-12.b: Given a page that is already open, when the connection is lost and the person adds a task, then the task is saved in the browser.

### REQ-13: Work on a phone and a computer
Everything the person can do works on a phone and on a computer.
- Source: 00-request.md, "It must work on a phone and on a computer"
- Suggested: on a screen 360 pixels wide, everything can be used without scrolling sideways
- Screen: yes
- REQ-13.a: Given a phone screen 360 pixels wide, when the person adds, changes, marks, filters and deletes tasks by touch, then each action works without sideways scrolling.
- REQ-13.b: Given a task title of 200 characters without spaces, when it is shown on a 360 pixel screen, then the whole title can be read and the page does not scroll sideways.
- REQ-13.c: Given a computer browser, when the person does the same actions with a mouse, then each action works.

### REQ-14: Work with the keyboard only
Everything the person can do works with the keyboard only.
- Source: 00-request.md, "and with the keyboard only"
- Suggested: it is always visible which control the keyboard is on
- Screen: yes
- REQ-14.a: Given no mouse or touch, when the person adds, changes, marks, filters and deletes tasks, then each action can be completed by keyboard with the current control visible.
- REQ-14.b: Given the delete question opened by keyboard, when the person cancels it by keyboard, then the task stays and the keyboard is still on that task.

### REQ-15: Show the page in English as "To-do list"
The page is in English and is named "To-do list".
- Source: 00-answers.md, "English, named ... To-do list"
- Screen: yes
- REQ-15.a: Given the web address, when the person opens the page, then the heading and the browser tab read "To-do list".
- REQ-15.b: Given any message from the page, such as a refused title or a failed save, when it appears, then it is in English.

### REQ-16: Hold at least 1,000 tasks
The list holds at least 1,000 tasks.
- Source: 00-answers.md, "at least 1,000 tasks in the list"
- Suggested: with 1,000 tasks, each action shows its result within 1 second
- Screen: no
- REQ-16.a: Given 999 saved tasks, when the person adds one and reloads, then all 1,000 are listed.
- REQ-16.b: Given 1,000 saved tasks, when the person adds, changes, marks, filters or deletes, then the result shows within 1 second.

## Must stay the same
- Nothing: this is a new app.

## Out of scope
- A server, accounts and sign-in.
- Use by more than one person, or sharing tasks.
- Sending the same list to another device or browser.
- Backup, export or import. Clearing the browser's data or losing the device loses the tasks.
- Opening the page without an internet connection.
- Other languages than English.
- Bringing back a deleted task.

## Later
- Save a copy of the tasks to a file and load it back.
- Open the page without internet after the first visit.
- Undo after deleting.
- Support for screen readers.

## Changes
- Review 1 (REQ-7): marks are now also updated when the person returns to the page and after any action; added REQ-7.d.
- Review 2 (REQ-10): while saved tasks can't be read, every change is refused and the data stays untouched; added REQ-10.d.
- Review 3 (REQ-9): the two-tab promise is limited to different tasks; for the same task the later change wins and a deleted task stays deleted; added REQ-9.d and REQ-9.e.
- Review 4 (REQ-10.b): now says the task is not in the list and the typed title and date stay in the form.
- Review 5 (REQ-11): nothing is loaded from other addresses and no network request is made after loading; REQ-11.a rewritten.
- Review 6 and 7 (suggestions): left as they are, because this correction covers points 1 to 5 only.
