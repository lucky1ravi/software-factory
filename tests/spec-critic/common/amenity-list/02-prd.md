# Amenities from a list

## Goal
Staff pick a property's amenities from a list, so that each amenity is written the same way. Visitors can then filter the public homes by amenity.

## Users
- Platform administrator: keeps the shared list.
- Staff who can edit properties: pick amenities on the property form, and add a missing one for their own company.
- Visitor: sees a home's amenities, and filters the search by them. Needs no account.
- Resident, owner and vendor: can't add amenities.

## Requirements

### REQ-1: Start with a shared list
PropertyOS comes with a list of amenities that is the same for all companies.
- Source: 00-answers.md, "PropertyOS comes with a shared list for all companies"
- Suggested: the list starts with these 12: Pool, Gym, Parking, Elevator, Laundry room, Air conditioning, Balcony, Garden, Playground, Storage, Security, Pets allowed
- Screen: yes
- REQ-1.a: Given two companies that added no amenities, when staff of each open the property form, then both see the same 12 amenities.
- REQ-1.b: Given a company that is created after the release, when its staff open the property form for the first time, then they see the shared list as it is at that moment.

### REQ-2: Add an amenity to the shared list
The platform administrator can add an amenity to the shared list. All companies can then pick it.
- Source: 00-answers.md, "the platform administrator keeps it"
- Suggested: a name has 1 to 40 characters, and can't be on the shared list already, where capitals and extra spaces don't count as a difference
- Screen: yes
- REQ-2.a: Given a shared list without "Sauna", when the platform administrator adds "Sauna", then staff of every company can pick it the next time they open the property form.
- REQ-2.b: Given a shared list with "Pool", when the platform administrator adds " pool", then nothing is added, and the page says that "Pool" is already on the list.
- REQ-2.c: Given an empty name or one of 41 characters, when the platform administrator saves it, then nothing is added, and the page says why.
- REQ-2.d: Given a company administrator, when they try to change the shared list, then they are refused, and the list stays the same.

### REQ-3: Rename an amenity on the shared list
The platform administrator can rename an amenity on the shared list. Properties that have it already keep the old name.
- Source: 00-answers.md, "the platform administrator keeps it"
- Source: 00-answers.md, "If an amenity is renamed or removed from the list, existing properties keep what they have."
- Suggested: a property keeps the old name until staff take it off on the property form, and the old name can't be picked again after that
- Screen: yes
- REQ-3.a: Given a property with "Gym", when the platform administrator renames "Gym" to "Fitness room", then that property still shows "Gym", and the list offers "Fitness room" instead of "Gym".
- REQ-3.b: Given a property that kept "Gym", when staff change only its address and save, then the property still has "Gym".
- REQ-3.c: Given a shared list with "Pool" and "Gym", when the platform administrator renames "Gym" to "Pool", then "Gym" keeps its name, and the page says that "Pool" is already on the list.

### REQ-4: Remove an amenity from the shared list
The platform administrator can remove an amenity from the shared list. Properties that have it already keep it.
- Source: 00-answers.md, "the platform administrator keeps it"
- Source: 00-answers.md, "If an amenity is renamed or removed from the list, existing properties keep what they have."
- Suggested: a property keeps the removed amenity until staff take it off on the property form, and it can't be picked again after that
- Screen: yes
- REQ-4.a: Given a property with "Storage", when the platform administrator removes "Storage", then that property still shows "Storage", and a property without it can no longer pick it.
- REQ-4.b: Given a property that kept "Storage", when staff take it off and save, then the property no longer has it, and the form no longer offers it.
- REQ-4.c: Given an amenity that was removed already, when the platform administrator removes it again from a page that was still open, then nothing else changes, and the page says that it is no longer on the list.

### REQ-5: Pick amenities on the property form
Staff who can edit properties pick a property's amenities from the list, instead of typing them. The picks belong to the whole property, with all its units.
- Source: 00-request.md, "Make this a list that they pick from."
- Source: 00-answers.md, "To the whole property, as today."
- Suggested: a property can have 0 to 30 amenities, so picking one isn't required
- Screen: yes
- REQ-5.a: Given a property without amenities, when staff pick "Pool" and "Gym" and save, then the property has exactly these 2.
- REQ-5.b: Given a property without amenities, when staff save the form with 0 picked, then it is saved without an error about amenities.
- REQ-5.c: Given a property form with 30 amenities picked, when staff try to pick one more, then it isn't picked, and the form says that 30 is the limit.
- REQ-5.d: Given a user who may not edit properties, when they try to change a property's amenities, then they are refused, and the property stays the same.
- REQ-5.e: Given a lost connection, when staff save their picks, then the form says that it wasn't saved, and the picks are still on the form.

### REQ-6: Add a missing amenity on the property form
Anyone who can edit properties can add a missing amenity to their company's own amenities, right on the property form. Residents, owners and vendors can't.
- Source: 00-answers.md, "Anyone who can edit properties can add a missing one on the spot, right on the property form."
- Source: 00-answers.md, "Residents, owners and vendors can't add amenities."
- Suggested: a name has 1 to 40 characters, and can't be one that the company can pick already, where capitals and extra spaces don't count as a difference
- Screen: yes
- REQ-6.a: Given a list without "Roof terrace", when a property manager who can edit properties adds it on the property form, then they can pick it there without leaving the form.
- REQ-6.b: Given a list with "Pool", when staff add "pool", then nothing is added, and the form says that "Pool" is already on the list.
- REQ-6.c: Given an empty name or one of 41 characters, when staff add it, then nothing is added, and the form says why.
- REQ-6.d: Given a resident, an owner or a vendor, when they try to add an amenity, then they are refused, and nothing is added.

### REQ-7: Keep a company's own amenities to that company
Only the company that added an amenity can pick it.
- Source: 00-answers.md, "A company can add its own amenities, and only that company can pick them."
- Screen: yes
- REQ-7.a: Given company A added "Roof terrace", when other staff of company A open the property form, then they can pick it.
- REQ-7.b: Given company A added "Roof terrace", when staff of company B open the property form, then it isn't offered.
- REQ-7.c: Given company A added "Roof terrace", when staff of company B try to save it on a property anyway, then they are refused, and the property stays the same.

### REQ-8: Keep typed amenities until the property is edited
Amenities that were typed by hand stay on a property until someone edits that property.
- Source: 00-answers.md, "What was typed by hand stays until someone edits that property."
- Suggested: the form shows the typed text next to the list with a note that saving removes it, and until then it stays visible where it is today, without an icon and not in the filter
- Screen: yes
- REQ-8.a: Given a property with the typed text "Swiming pool", when the list is released and nobody edits the property, then the text is still there, unchanged.
- REQ-8.b: Given a property with the typed text "Swiming pool", when staff pick "Pool" and save the form, then the property has "Pool", and the typed text is gone.
- REQ-8.c: Given a property with typed text, when staff open the form and leave without saving, then the typed text is still there.
- REQ-8.d: Given a property without typed text, when staff open the form, then the form shows neither typed text nor the note.

### REQ-9: Give every amenity an icon
Every amenity has an icon, both on the shared list and among a company's own amenities.
- Source: 00-answers.md, "Every amenity has an icon."
- Suggested: whoever adds an amenity picks 1 of 30 icons that come with PropertyOS, and without a pick it gets one general icon
- Screen: yes
- REQ-9.a: Given the shared list at the start, when staff open the property form, then each amenity has an icon next to its name.
- REQ-9.b: Given staff add "Roof terrace" and pick an icon, when they save the property, then "Roof terrace" shows with that icon.
- REQ-9.c: Given staff add "Roof terrace" without picking an icon, when it is added, then it has the general icon.

### REQ-10: Show amenities on a home's page
Visitors see the amenities with their icons on the home's own page.
- Source: 00-answers.md, "Visitors see the amenities with their icons on a home's page"
- Suggested: a home whose property has no amenities shows no amenities section
- Screen: yes
- REQ-10.a: Given a live home in a property with "Pool" and "Gym", when a visitor opens its page, then they see both names, each with its icon, and no other amenity from the list.
- REQ-10.b: Given a live home in a property without amenities, when a visitor opens its page, then there is no amenities section.
- REQ-10.c: Given a home whose listing is paused, when a visitor searches the public site, then neither the home nor its amenities are shown.

### REQ-11: Filter homes by amenity
Visitors can filter the search by amenities. The filter finds every live home in a property that has them.
- Source: 00-request.md, "Visitors should be able to filter homes by it."
- Source: 00-answers.md, "The filter then finds every live home in that property."
- Suggested: a home must have all picked amenities and fit the other filters, and if none does, the page says "No homes match"
- Screen: yes
- REQ-11.a: Given a property with "Pool" and 3 live homes, when a visitor filters by "Pool", then all 3 homes are in the results.
- REQ-11.b: Given one home with "Pool" and another with "Pool" and "Gym", when a visitor filters by both, then only the second home is in the results.
- REQ-11.c: Given no live home that has both "Pool" and "Gym", when a visitor filters by both, then the page says "No homes match".
- REQ-11.d: Given a property with "Pool" that has 1 live and 1 draft listing, when a visitor filters by "Pool", then only the live one is in the results.

### REQ-12: Offer the amenities that homes have in the filter
The filter covers the amenities that visitors see on homes, including a company's own ones.
- Source: 00-answers.md, "Visitors see the amenities with their icons on a home's page, and can filter the search by them."
- Suggested: the filter offers each amenity that at least 1 live home has, also after it was renamed or removed on the list, and shows the same name from two companies once
- Screen: yes
- REQ-12.a: Given a live home with company A's own amenity "Roof terrace", when a visitor opens the filter, then "Roof terrace" is offered, and finds that home.
- REQ-12.b: Given companies A and B both added "Roof terrace" and each has a live home with it, when a visitor opens the filter, then "Roof terrace" is offered once, and finds both homes.
- REQ-12.c: Given "Storage" was removed from the list and 1 live home kept it, when a visitor opens the filter, then "Storage" is offered, and finds that home.
- REQ-12.d: Given no live home has "Garden", when a visitor opens the filter, then "Garden" isn't offered.

## Must stay the same
- The other filters, the sorting and the pages of the public homes site work as before.
- Only live listings are public.
- The other fields on the property form, and who may edit a property, stay as they are.
- Each company's data stays separate. Only amenities on live homes are visible to visitors.
- The audit log still records who changed what on a property, including its amenities.

## Out of scope
- Amenities for each unit: they belong to the whole property.
- Correcting typed amenities automatically, such as "Swiming pool" to "Pool".
- Passing a new name or a removal on to properties that have the amenity already.
- Adding amenities as a resident, owner or vendor.

## Later
- Let a company rename or remove its own amenities, for example after a spelling mistake.
- Offer to clear the filters when no home matches.
- Show amenities on the cards in the search results.
- Show staff which properties still have typed amenities.
