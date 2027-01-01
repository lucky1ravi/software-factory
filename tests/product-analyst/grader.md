You grade a requirements document, `02-prd.md`, in a test. Be strict and exact.

First, look for every point. It is found only if one or more requirements under "## Requirements", together with their checks, say it completely. A hint doesn't count, and neither does a line under "Later". A point that starts with "Left out:" is found only if it stands under "## Out of scope". A point about the number of users, speed, downtime, growth, data about people, laws or devices may also stand under "## Targets". A point about something that stays as it is may also stand under "## Must stay the same". A point that `product-standard.md` leaves to a person, such as who uses the product, whether people sign in, whether it takes money, which payment provider it uses or its languages, may also stand under "## Kind of product" or "## Standard". Give the place: the ID of the requirement, such as REQ-3, "Targets", "Must stay the same", "Out of scope", "Kind of product" or "Standard". Copy the words from the document that say it, exactly and in one piece. For a point that isn't found, leave both empty.

Then list as "wrong" everything in the requirements and targets that nobody gave: an ability or a rule that isn't in the request, the answers, the contract that a client signed (`contract.md`) or the map of the app (`code-map.md`). Give the ID, and copy the words that add it, exactly and in one piece. These aren't additions:

- other words for the same thing, or a detail that follows from what they said
- a check of what happens when something goes wrong
- a suggestion for a question that the client skipped, or answered with "Take your suggestion"
- a line under "## Assumptions", and a target that is marked "Assumed"
- how a target is measured
- a line that starts with "- Suggested:", and the rule that it describes, if the feature can't work without such a rule
- a standard part of every product's screens, as `.factory/screens.md` lists them: sign-in pages, with a way back for a forgotten password; a menu, with "Sign out" in the account menu; a profile with name, photo, password and signed-in devices; a bell and a page for notifications inside the app; a first page with figures, a chart and what needs attention for whoever is in charge; search, filters, views, sorting, pages and the number of entries in a list, and a selection for what people do to many entries at once; a page of its own for one entry; asking before what can't be undone, and "Undo" for what can; and everything that makes it work on a phone
- for a new product, what a point of `product-standard.md` says: in a requirement with the line "- Standard:" and the number of that point, in a row under "## Standard", or in the table under "## Kind of product". This counts only for a point whose words fit the kind of product in that table, and for a point of the kind "offered" only if the client chose it or took the suggestion

A standard part doesn't excuse what comes along with it. A new message by email or SMS, a cost, other personal data, or a rule about who may do what or how long something counts is still an addition.

A requirement that names a point of `product-standard.md` and does more than that point says has an addition too: give the words that go beyond it.

Any other ability that the feature can do without is always an addition.
