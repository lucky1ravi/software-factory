# Notes on the prototype

## What I chose
- Each ticked person has a number field beside their name under "Who shared it", headed "Shares (1 to 20)". An unticked person has none.
- The field accepts any text. A wrong one is marked and refused on "Save dish" with "Shares must be a whole number from 1 to 20."
- "Save dish" and "Cancel" stay at the foot of the sheet while a long list of names scrolls.
- The dish list keeps names in the order the people were added.
- Colours follow `brand.md` (blue). `code-map.md` says `index.css` has a green brand, so check which one the live app shows.
- I had no pictures of the app. The page frame follows `brand.md` and `code-map.md`. Wording they don't give is my own: "Add friend", "Rename", "Change", the footer and most messages, including the one about another tab. The build keeps the app's real wording.
- Personal data: the only new data is the number of shares (P1); it can be changed and cleared (P4), nothing is sent (P9), and all names are invented (P10).

## Not in the prototype
- REQ-1.a, REQ-6.c: keeping numbers after a reload. A new page load starts the sample data again.
- REQ-1.d and REQ-6.a: no real second tab or old saved bill. Each is shown as its own screen with sample data.

## Changes
- First version.
- REQ-5: a dish with a long list of names now shows the name and price on top, the list across the whole row, and the buttons below it.
