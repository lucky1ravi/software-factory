# Review of the prototype

## Issues

### 1. Should fix: The "not saved" message can be out of sight
- About: REQ-10
- Screen: not-saved
- Problem: The message stands only at the top of the page, and the page does not scroll to it. On a phone, a person who marks or deletes a task far down the list (for example "Sort the photos from the summer holiday") sees nothing happen and no message, although REQ-10 asks for "a visible message". This follows from the code of `index.html`; the pictures show only a failed add, at the top of the page.
- Fix: Keep the message in view wherever the person has scrolled, for example by making it stick to the top of the window.

### 2. Suggestion: Error messages look washed out in the pictures
- About: REQ-1, REQ-10
- Screen: add-empty-title, add-long-title, change-empty-title, not-saved, unreadable
- Problem: The messages fade in over 0.6 seconds, and the pictures appear to catch them half faded, so a client who sees the pictures may find them hard to read.
- Fix: Remove the fade, or start it at full opacity and flash something other than the text.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| list | in | REQ-1 to REQ-8, REQ-13 to REQ-15 |
| long-title | in | REQ-13.b |
| empty | in | REQ-5, "a view with no tasks says that there are none" |
| done-empty | in | REQ-5.b |
| add-empty-title | in | REQ-1.c |
| add-long-title | in | REQ-1.d |
| change | in | REQ-3 |
| change-empty-title | in | REQ-3.b |
| delete | in | REQ-4 |
| not-saved | in | REQ-10.a, REQ-10.b |
| unreadable | in | REQ-10.c, REQ-10.d |
