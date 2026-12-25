# Review of the prototype

## Issues

### 1. Should fix: The footer promises to keep a bill that can't be saved
- About: REQ-13
- Screen: no-save
- Problem: The message at the top says the bill "will not be kept after you close the page", but the footer on the same screen still says "Your bill stays on this phone until you clear it." A client would see two opposite statements, and a bill keeper who reads the footer could close the page and lose the bill (REQ-13.b).
- Fix: While the browser can't save, leave the first sentence out of the footer and keep only "Once open, this page works without internet."

### 2. Suggestion: The shares are far down on a phone
- About: REQ-11, REQ-17
- Screen: bill, people-full, dishes-full
- Problem: "Who pays what" comes after all the people, dishes, tax and tip, so with a long bill the bill keeper has to scroll a long way to see the result.
- Fix: Nothing has to change; if wanted, move the result higher or keep the total in view on a phone.

### 3. Suggestion: The counters were not asked for
- About: REQ-1, REQ-4
- Screen: bill
- Problem: No requirement asks for "3 of 20" and "5 of 100"; the requirements only ask the page to say the limit when it is reached.
- Fix: Nothing has to change; drop the counters if the client doesn't want them.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| bill | in | REQ-1 to REQ-8, REQ-11 |
| empty | in | REQ-11.b, REQ-18.b |
| name-refused | in | REQ-1.b |
| rename-refused | in | REQ-2.b |
| people-full | in | REQ-1.c, REQ-17.b |
| dish-add | in | REQ-4 |
| dish-price | in | REQ-4.b |
| dish-nobody | in | REQ-4.c |
| dish-change | in | REQ-5.b |
| dishes-full | in | REQ-4.d |
| no-dishes | in | REQ-6.b |
| rate-refused | in | REQ-7.b, REQ-8.b |
| held | in | REQ-3.b, REQ-12 |
| clear | in | REQ-14 |
| offline | in | REQ-16 |
| no-save | in | REQ-13.b |
| unreadable | in | REQ-13.c |
| other-tab | in | REQ-13.d |
| cleared-tab | in | REQ-14.c |
