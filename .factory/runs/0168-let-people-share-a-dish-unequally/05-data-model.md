# Data: Unequal shares of a dish

There is no database. The bill is one text entry, `bill-splitter.bill`, in the local storage of the browser. Each phone has its own.

## Tables
### Dish, inside `dishes` of the saved bill (changed)
| Column | Type | Rules |
| --- | --- | --- |
| name | text | Not changed: 1 to 40 characters |
| price | whole number, paise | Not changed: 1 to 1,00,00,000 |
| who | list of person ids | Not changed. It alone says who shares the dish |
| shares | object, person id to number; may be missing | New. Holds only the numbers that are not 1. Left out when every number is 1 |

Example, with Asha (id 1) at 2 and Ravi (id 2) at 1:

`{ "name": "Paneer tikka", "price": 30000, "who": [1, 2], "shares": { "1": 2 } }`

Rules when a bill is read:
- `shares` is missing, or a plain object (not a list, not null) in which every value is a whole number from 1 to 20. A saved 1 is accepted too. Anything else makes the bill unreadable, as any broken rule does today.
- A ticked person without a number has 1.
- A number for a person who isn't in `who` is accepted and ignored. A tab with the old page can leave one behind when it removes a person.

People, tax and tip are saved as before.

Rules when a bill is changed:
- Saving a dish replaces the whole dish, with the numbers of the people ticked now.
- Removing a person takes their id out of `who` and out of `shares` in every dish. If `shares` is then empty, it is left out.
- Renaming a person changes nothing here, because the numbers belong to the id.

## Migration
1. Release the new page. It reads bills with and without `shares`. Opening an old bill rewrites nothing; `shares` is first written when somebody saves a number other than 1. The old page, still open in a tab, keeps working: it ignores the field, so it can still open the bill and does not call it unreadable.

What such an old tab does until it is reloaded:
- It splits every dish equally, so its amounts differ from those in a new tab.
- Changing a dish there removes the numbers of that dish. Other dishes keep theirs.

We can't prevent this, because the old page's code is already in that tab. It affects only somebody who has the bill open in an old and a new tab at once.

## Going back
Release the earlier version, as `infra/README.md` describes. Bills still open, with the same people, dishes, prices, tax and tip. Nothing has to be undone.

Something will be missing: the old page shows equal amounts, without saying so, even for dishes with different numbers. The numbers stay in the saved bill and count again when the new version returns, except on dishes that were changed in between.

## Personal data
- The number of shares of each person on a dish. It is needed to work out what each person pays (P1). Nothing else is new.
- It stays in the browser on the phone and is sent to nobody (P9).
- The bill keeper sees and corrects it in the dish sheet (P4).
- It is kept as long as the bill. "Clear" erases it with the whole bill, after asking first, and it can't be brought back. Removing a dish or a person removes their numbers too (P5). No timed deletion is added, because the bill keeper decides, as today.
- Tests use invented people and amounts only (P10).
