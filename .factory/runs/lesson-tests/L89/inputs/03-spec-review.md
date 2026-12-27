# Review of the requirements

## Issues

### 1. Should fix: The change log doesn't say how a position is named
- About: REQ-17
- Line: 02-prd.md, "then there is an entry with the recruiter, the position, the field"
- Line: 02-prd.md, "then both are kept as separate positions."
- Problem: Several positions may share a code name, and nothing says what the log shows for "the position", so with the code name alone the admin can't tell which seat was changed, and two testers could disagree on REQ-17.a.
- Fix: Add a "Suggested" line that the change log names a position by its code name and title, and that positions with both the same look alike there, and use this in REQ-17.a.

### 2. Suggestion: Say whether the filters stay after opening a position
- About: REQ-7, REQ-8, REQ-9, REQ-10
- Line: 02-prd.md, "A user can filter the list by one status."
- Problem: Nothing says whether the filters and page are still set when a user comes back from a position to the list.
- Fix: Add a "Suggested" line that going back from a position keeps the filters and the page.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks to add positions with these fields and rules |
| REQ-2 | in | The request's date rule and the accepted answer on India's date |
| REQ-3 | in | The request asks to edit positions |
| REQ-4 | in | The request's reopening rule and the accepted answer on status changes |
| REQ-5 | in | The accepted answer on two people editing at once |
| REQ-6 | in | The request asks to list positions |
| REQ-7 | in | The request asks to filter by status |
| REQ-8 | in | The request asks to filter by skill |
| REQ-9 | in | The request asks to filter by location; the answer says which locations are offered |
| REQ-10 | in | The request asks to open one position |
| REQ-11 | in | The request asks for CSV download; the answer sets rows and columns |
| REQ-12 | in | The accepted answer asks for a Skills screen |
| REQ-13 | in | The request lets all three roles add a skill |
| REQ-14 | in | The accepted answer lets recruiters and admins add a skill on the position form |
| REQ-15 | in | The request lets only the admin rename a skill |
| REQ-16 | in | The request says nothing is deleted |
| REQ-17 | in | The request says every change goes into the change log |
| REQ-18 | in | The request says every change goes into the change log, which includes skills |
