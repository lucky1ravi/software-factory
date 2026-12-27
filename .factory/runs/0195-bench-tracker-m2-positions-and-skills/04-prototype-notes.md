# Notes on the prototype

## What I chose
- Skills on a position are picked one at a time from a list and shown as "Remove ..." buttons; a new skill has its own field below.
- The list is a table on a laptop and cards on a phone. The code name opens the position.
- Dates read "27 Dec 2026" on screen and 2026-12-27 in the CSV.
- The download shows the first lines of the file on the page instead of saving a file.
- The top bar shows the person's email, as `brand.md` says (`code-map.md` says name). "Sign out" and "User management" are plain text.
- "Bench Tracker" leads to the home page on the recruiter's screens; only the recruiter has a home entry, and the other roles' home pages would carry the same two links.
- The change log keeps its date and "Changed by" filters and its download. Skills in it are listed as one value, "AWS; Java".
- The admin's position detail and forms open inside the admin's "Positions" entry.
- "Could not load" is shown for the list only; one position and the Skills screen would say it the same way. A failed skill add has no entry of its own.
- Made-up users: Priya Nair (recruiter), Arjun Mehta (delivery manager), Kavita Rao (admin). 64 sample positions, so the list has two pages.

## Not in the prototype
- REQ-1.e, 3.c, 4.d, 6.d, 6.e, 11.e, 12.d, 16.b: refusals by the server, checked in the built app. On screen, the delivery manager is simply offered no add or edit action.
- REQ-1.f, 13.d, 17.d: double press, two saves at the same moment and a change log that cannot be written happen on the server.

## Changes
- First version.
- Change log: in "Changed by", the email now stands on its own line without brackets, and the column is wider.
