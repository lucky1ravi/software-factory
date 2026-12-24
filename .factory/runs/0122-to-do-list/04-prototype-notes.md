# Notes on the prototype

## What I chose
- One page: the new-task form stands beside the list on a computer and above it on a phone.
- Look: white, one deep blue, system font, rounded corners.
- A round button marks a task done or not done. Done tasks are struck through and labelled "Done".
- A past-due task shows "⚠ Past due", a red edge and a light red background.
- A task is changed in its own place in the list. Escape cancels a change or the delete question.
- After cancelling, the keyboard returns to the same task. After deleting, it moves to a neighbouring task.
- Dates read like "Thu, 24 Dec 2026", and today's date also says "(today)". The date field follows the device's own format.
- When saved tasks can't be read, no open count is shown, because it isn't known.
- The wording of all messages is mine, apart from what the requirements prescribe.
- The sample tasks are dated from the device's date, so the past-due ones stay past due.

## Not in the prototype
- REQ-9: keeping tasks in the browser and the two-tab rules. A new page load starts again.
- REQ-11: sending nothing is a property of the finished page, with no screen of its own.
- REQ-12: opening from a web address is not shown.
- REQ-16: holding 1,000 tasks and the speed limit are not shown.

## Changes
- First version.
- REQ-10: the "not saved" message now stays at the top of the window while scrolling, and the chosen control is not left hidden behind it.
