# 2. A rename replaces the amenity, and properties stay linked to the old one

Status: proposed

## Context
Properties keep what they have when a shared amenity is renamed or removed (REQ-3, REQ-4). The old name can't be picked again, but it must survive a change of address. Visitors still see it and can filter by it (REQ-12). So the old name and icon must stay somewhere. This is expensive to change later, because every property's picks depend on it.

## Decision
The name of an amenity never changes. A rename marks the old row as removed and adds a new row with the new name and the same icon, in one transaction. A removal only marks the row. A property's pick is a link to a row, and stays when that row is marked. The filter compares names, not links.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Replace the row, and link to it (chosen) | 0 | Someone later changes a name directly, and all properties change with it | Chosen |
| Copy the name and icon to each property | 0 | A save has to tell a kept name from a new pick by its text | The filter gets simpler. But the check that a company may pick an amenity gets weaker, because the pick has no link to who owns it |
| Change the name in place, and keep a history of names | 0 | Each reader has to find the name that was valid at the time of the pick | Needs a third table and harder queries for the same result |

## Consequences
- Good: a rename or a removal touches no property, so it's fast and can't stop halfway.
- Good: the database can check that each pick belongs to the company or the shared list.
- Bad: old rows stay in the table, and the same name can be there more than once. The form and the filter have to show it once.
- Bad: if someone wants a corrected spelling to reach all properties later, that needs a separate step that moves the links.
