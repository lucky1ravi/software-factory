# 1. The numbers of shares are saved in an optional field beside the list of ticked people

Status: proposed

## Context
REQ-1 needs a number for each person on a dish, kept with the bill. REQ-6 needs bills from before this change to open exactly as they did.

The bill lives only in the browser of each phone, so we can't convert it for people or repair it later. Whatever form we choose, the page has to read it for as long as such bills exist.

The old page also matters. It can still be open in a tab during the release, and we may have to go back to it. It checks the saved bill strictly: if `who` isn't a list of person ids, it calls the bill unreadable, shows an empty one, and overwrites the saved bill at the next change. It ignores fields that it doesn't know.

## Decision
A dish keeps `who` as it is. A new optional field, `shares`, maps a person's id to their number, only for numbers other than 1. A missing field or a missing id means 1. `who` alone decides who shares the dish.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Optional `shares` by person id, beside `who` (chosen) | 0 | The old page shows equal amounts without a warning | Chosen |
| Turn `who` into a list of people with their number | 0 | The old page finds the bill unreadable and can overwrite it | It is the tidiest form, with one place for each sharer. But an old tab, or going back, could lose a whole bill, and the page would have to read two forms |
| Optional list of numbers in the same order as `who` | 0 | When the old page removes a person, `who` gets shorter and the list doesn't | It is short, but numbers could then belong to the wrong person, and nobody would notice |

## Consequences
- Good: old bills need no conversion, and equal dishes are saved exactly as before.
- Good: an old tab, or going back to the old version, never loses a bill because of this change.
- Bad: who shares a dish and how much are in two places. The code must always start from `who`, and removing a person must clean up both.
- Bad: an old tab shows equal amounts until it is reloaded, and drops the numbers of a dish that is changed there. The same is true for everyone after going back.
