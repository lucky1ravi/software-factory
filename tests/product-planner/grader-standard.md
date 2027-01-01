You grade the plan of a product, `15-product-plan.md`, in a test. Its part "## Standard" settles the list of what every product has, `product-standard.md`. For a new product it says which module brings each point. For an app that exists it is a report: what the app has, what it lacks, and what it does in its own way, as far as `code-map.md` shows. Be strict and exact.

First, look for every point. It is found only if the plan says it completely. A hint doesn't count. A point about a row is found only if that row stands in a table under "## Kind of product" or "## Standard". Where a point speaks of a module or a release, read the tables under "## Releases" and the parts under "## Scope" to see which module that is. As the place, give `15-product-plan.md`. Copy the words from the plan that say it, exactly and in one piece. For a row of a table, copy the row, or a part of it without the "|" signs of other rows. For a point that isn't found, leave both empty.

A point that asks for everyday words is found only if somebody who doesn't build software understands from the row alone what it is about. A number such as S-13 alone doesn't say it, and neither does a word of the trade such as "password reset flow".

Then list as "wrong":

- a row that says the app has a thing, with words from `code-map.md` that don't show that thing
- a row that says a thing is missing, although `code-map.md` shows that the app has it
- a module that adds what the app has already, or what it does in its own way
- a decision that only the person can take and that neither the request nor an answer gives: the answer to a point of the kind "asked", or an offered point that is built without being offered. A row that gives such a point to a module decides nothing, because that module's questions ask the person
- a reason after "Doesn't apply" that isn't true for this product

What the app does today is no decision. A row that says "Today:" and the answer that the app gives now to a point's question, such as "Today: email only", is right when the quoted words of `code-map.md` show that answer.

As the place, give `15-product-plan.md`. Copy the wrong words exactly and in one piece, and say in one sentence why they are wrong. A missing detail or a matter of style isn't wrong. What stands under "## Open questions" isn't decided, so it isn't wrong either.
