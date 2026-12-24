# Data: To-do list

All data lies in the person's browser, in an IndexedDB database named `todo-list`, version 1. We have no database.

## Tables
### tasks (new, an object store with the key `id`)
| Column | Type | Rules |
| --- | --- | --- |
| id | number | Given by the browser's database, always rising (`autoIncrement`), never changed or used again. A higher number means added later |
| title | text | 1 to 200 characters, without spaces at the start and end |
| due | text | `YYYY-MM-DD`, or empty when there is no due date. The year can have more than 4 digits. No time and no time zone |
| done | true or false | False for a new task |

- The browser's database doesn't check these rules. The task store checks them before writing and after reading.
- If one saved task breaks a rule, the whole list counts as unreadable. Nothing is then written, so nothing is lost.
- "Past due" and the number of open tasks are worked out and not saved.
- There are no extra indexes: the page reads all tasks and sorts them itself.

## Migration
1. When the page opens in a browser for the first time, it creates the database with the empty store `tasks`. This is a new app, so there is no old version that could be disturbed. If two tabs open at once, the browser lets only one of them create it.

## Going back
Before the first release there is nothing to go back to. If the page is taken offline, the tasks stay in each browser, but the person can't see them until the page is back at the same address. No release may delete or re-create the database.

## Personal data
- The titles and due dates, which can contain anything the person types. They stay in this browser and are never sent. We can't see, restore or delete them.
- The person deletes one task with "Delete", after a question. It can't be brought back. Clearing the browser's data for this address deletes all tasks, and there is no backup, as the requirements say.
- Anyone who uses the same browser profile can read the tasks.
- CloudFront sees the visitor's internet address while it delivers the page. We keep no access logs.
