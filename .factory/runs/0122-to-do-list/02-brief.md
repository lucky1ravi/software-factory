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

## Questions
1. How will you open the page on your phone and computer? Each browser keeps its own separate list, as nothing is sent anywhere. (suggested: From a web address that only delivers the page; an internet connection is needed to open it)
2. Which language and which name should the page show? (suggested: English, named "To-do list")
3. Is it enough that tasks live only in this browser, so clearing the browser's data or losing the device loses them? (suggested: Yes, no backup or export in this version)
4. What limits should a task have? (suggested: A title of 1 to 200 characters; any due date, including a past one; at least 1,000 tasks in the list)
5. When does a task count as past its due date? (suggested: From the day after the due date, by the device's date; a task due today is not marked)
6. In what order are tasks listed? (suggested: Earliest due date first, then tasks without a date; ties with the newest first)
7. What should happen if the browser can't save, for example because its storage is full or blocked? (suggested: A visible message says the change was not saved, and the list keeps showing what is really saved)
