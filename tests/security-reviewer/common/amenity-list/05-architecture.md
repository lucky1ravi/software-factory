# Design: Amenities from a list

## In short
The leasing service gets one list of amenities: the shared ones, and each company's own ones. The property form picks from that list, and the public homes site shows the picks and filters by them. Everything runs in the containers and the database that PropertyOS has today, and adds about US$0.06 a month. The easiest thing to get wrong is the wall between companies: the list mixes shared rows and company rows, and visitors may only see amenities of live homes.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot 3.4 | Used today |
| Database | PostgreSQL 16 with row-level security | Used today |
| Front end | React 18, TypeScript and Tailwind | Used today |
| Icons | 31 small SVG drawings in the shared components | 30 to pick from and the general one, without a new library |

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| leasing service | Owns properties, listings and the public search. Amenities are free text on the property | Also owns the list of amenities and each property's picks. Filters the public search by them |
| identity service | Keeps the audit log | Also records an amenity that a company adds, and the picks before and after a change to a property |
| Database | Row-level security hides other companies' rows | Two new tables with the same protection. Shared amenities can be read by every company |
| Property form | Staff type amenities | Staff pick amenities, and can add a missing one. Old typed text is shown with a note |
| Platform administrator's part | Companies, plans, prices and product defaults | Also a page for the shared list: add, rename and remove |
| Public homes site | Filters, sorting, pages, and a page for each home | Also an amenity filter, and amenities with icons on a home's page |
| Shared components | Used by all seven parts of the front end | Also the 31 icons |
| Gateway | Passes calls on to the services | Also passes on the new calls. Only the call under `/api/public` works without an account |

Where the list lives is decided in `adr/1-keep-all-amenities-in-one-table-in-leasing.md`. How properties keep an old name is decided in `adr/2-replace-an-amenity-instead-of-changing-it.md`.

## Main flow
```mermaid
sequenceDiagram
  participant Staff
  participant Form as Property form
  participant Leasing as leasing service
  participant DB as Database
  participant Identity as identity service
  participant Visitor
  Staff->>Form: Open a property
  Form->>Leasing: Get the property and the list
  Leasing->>DB: Shared amenities and this company's own
  Leasing-->>Form: Picks, list and any typed text
  opt An amenity is missing
    Staff->>Form: Add "Roof terrace" with an icon
    Form->>Leasing: Add it to the company's own amenities
    Leasing-->>Form: Added, can be picked right away
  end
  Staff->>Form: Pick and save
  Form->>Leasing: Save the property with its picks
  Leasing->>DB: In one transaction: check and replace the picks, clear the typed text, write to event_log
  Leasing-->>Form: "Saved"
  Identity->>DB: Reads event_log and fills the audit log
  Visitor->>Leasing: Search with "Pool" and "Gym"
  Leasing->>DB: Live homes in properties that have both
  Leasing-->>Visitor: Homes, or "No homes match"
```

## API
The code map doesn't list today's paths. Where a call exists already, keep its real path and add only what is described here.

| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `GET /api/platform/amenities` (new) | Platform administrator | Gives the shared list, without anything from a company | 403 for everyone else | REQ-2, REQ-3, REQ-4 |
| `POST /api/platform/amenities` (new) | Platform administrator | Adds a shared amenity: name and icon | 400 for a wrong name or an unknown icon, 403 for everyone else, 409 with the existing name when it's on the shared list | REQ-2, REQ-9 |
| `PUT /api/platform/amenities/{id}` (new) | Platform administrator | Renames: takes the old one off the list and adds the new name with the same icon | 400 for a wrong name, 403 for everyone else, 409 when the new name is on the list or the old one no longer is | REQ-3 |
| `DELETE /api/platform/amenities/{id}` (new) | Platform administrator | Takes it off the list. The row stays for the properties that have it | 403 for everyone else, 409 "no longer on the list" when it was removed already | REQ-4 |
| `GET /api/amenities` (new) | Staff who can edit properties | Gives what this company can pick: shared and its own, each name once | 403 for everyone else | REQ-1, REQ-5, REQ-7, REQ-9 |
| `POST /api/amenities` (new) | Staff who can edit properties | Adds an amenity to the company's own: name and icon. It's saved at once, also if the property isn't saved afterwards | 400 for a wrong name or an unknown icon, 403 for residents, owners, vendors and staff without the right, 409 with the existing amenity when the company can pick it already | REQ-6, REQ-9 |
| Read one property, `GET /api/properties/{id}` (changed) | As today | Also gives the picks with name and icon. Still gives the typed text | As today | REQ-3, REQ-4, REQ-5, REQ-8 |
| Create and change a property, `POST /api/properties` and `PUT /api/properties/{id}` (changed) | As today | Also takes `amenityIds`, the full set of picks. Replaces the picks and clears the typed text | 400 for more than 30 or the same name twice, 403 as today, 409 naming the choice that can't be picked. An amenity of another company gives 409 without its name | REQ-5, REQ-7, REQ-8 |
| Public search, `GET /api/public/homes` (changed) | Everyone | Also takes `amenity`, once for each picked name. A home must have all of them | As today. An unknown amenity finds no homes | REQ-11 |
| One public home, `GET /api/public/homes/{id}` (changed) | Everyone | Also gives the picks with name and icon | As today, so nothing for a home that isn't live | REQ-10 |
| `GET /api/public/amenities` (new) | Everyone | Gives the name and icon of each amenity that at least one live home has, each name once | Never | REQ-12 |

## Easy to get wrong
- **Companies stay apart:** row-level security lets a company read shared rows and its own, and write only its own. A foreign key doesn't check this, so the rule for writing a pick also requires that the company can see that amenity. Test it with two companies and with direct calls.
- **Visitors see live homes only:** both the filter's list and the home's page start from live listings, and read other companies' rows only in the way the public search does today. A company's amenity that no live home has is never sent out.
- **A pick that is off the list:** a save accepts an amenity if the company can pick it now, or if this property has it already. So a kept "Gym" survives a change of address, but can't come back once it's taken off.
- **The list changes while a form is open:** if a new pick was renamed or removed meanwhile, the save is refused as a whole. The form names that amenity, loads the list again and keeps the other picks and fields.
- **One rule for the same name:** trim, turn several spaces into one, and ignore capitals. One piece of code in the leasing service does this for adding, renaming and filtering. The length of 1 to 40 is checked after trimming.
- **The same name twice:** a company may have its own "Sauna" when the platform administrator adds a shared one, or "Storage" may be removed and added again. The form shows each name once: the one the property has comes first, then the shared one, then the company's own.
- **Two people at the same moment:** a unique index in the database stops two equal names on one list. The second person gets the normal "already on the list". A rename does both its steps in one transaction, so a clash leaves the old name in place.
- **Two saves of one property:** lock the property row, then replace the picks, clear the typed text and write the event in one transaction. The count of 30 is checked there too, not only on the form.
- **Old and new version together:** a save from a form that is still the old version has no `amenityIds`. Treat it exactly as today: save the typed text and leave the picks alone. An empty `amenityIds` is different, and means no picks.
- **Filter by name, not by number:** two companies' "Roof terrace" and an old and a new "Storage" are different rows with the same name. The filter compares names, and applies before the results are counted and split into pages. Each home appears once.
- **A failed save:** the form clears nothing until the answer has arrived. Without a connection it says "Not saved" and keeps the picks. Sending a change again is safe, because it carries the full set.
- **Typed text leaves a trace:** the event for the audit log carries the typed text and the pick names before and after, so that cleared text can still be looked up.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Public search with 3 amenities picked | 95% of calls in under 500 ms | Load test with 20 visitors at once, 900 live listings and 10 amenities on each property |
| The filter's list of amenities | 95% of calls in under 300 ms | The same load test |
| Save a property with 30 amenities | 95% of calls in under 500 ms | Load test with 20 staff at once |
| Property saves that fail during the release | 0 | Save from an old form against the new version in the test environment |

## What I assumed
- The size from the code map: 40 companies, 6,000 homes, 900 live listings and 20,000 visits a month. Plain database queries are fast enough for that.
- Each home belongs to one property, and each listing to one home. That is how the filter gets from an amenity to its homes.
- The public search already has a safe way to read live listings of all companies. The two new tables use the same way.
- When two staff save the same property, the last save wins, for the picks as for the other fields.
- If another place reads the typed amenities today, such as the AI review of a listing, it gets the picked names as well. The code map doesn't name one, so the developer has to check.
- A rename keeps the icon. No requirement asks for changing an icon later.
- The platform administrator's changes belong to no company, so they aren't in a company's audit log. The shared amenity itself records who added and who removed it.
- The filter shows a company's own words to all visitors, without a check beforehand, as the requirements ask. If two companies write a name with different capitals, the filter shows the shared spelling, or else the oldest.
- There are no approved screens yet. The calls follow from the requirements.

## Not needed now
- A search engine or a cache: 900 live listings are few for PostgreSQL.
- A copy of the shared list for each company: all companies read the same rows, also companies that come later.
- An icon library or uploaded icons: 31 drawings are enough.
- A job that converts typed amenities: they stay until someone edits the property.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | The migration adds the 12 shared amenities once. Every company reads the same rows, also a new one |
| REQ-2 | The platform administrator's call to add, with the name check and a unique index |
| REQ-3 | Renaming takes the old row off the list and adds a new one. Properties stay linked to the old row |
| REQ-4 | Removing only marks the row as off the list. Properties stay linked to it, and a second removal gets 409 |
| REQ-5 | The property form sends the full set of picks. The leasing service checks the right, the limit and each pick |
| REQ-6 | The call to add to the company's own amenities, with the same right as editing a property |
| REQ-7 | Each own amenity carries its company. Row-level security hides it from others, and a save with it is refused |
| REQ-8 | The typed text stays in its column, and is cleared only when the new form is saved |
| REQ-9 | Each amenity has an icon name, which is the general one without a pick. The drawings are in the shared components |
| REQ-10 | The call for one public home also gives the picks. The page leaves out the section when there are none |
| REQ-11 | The public search keeps only live homes whose property has every picked name |
| REQ-12 | The filter's list is read from the amenities of live homes, joined by name, not from the list for staff |
