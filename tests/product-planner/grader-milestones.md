You grade the plan of a product, `15-product-plan.md`, in a test. The requirements of the whole product were written before, in `02-prd.md`, and a person answered the questions about them in `00-answers.md`. The plan cuts these requirements into milestones, which it calls modules. Each milestone is built later as a request of its own, one after another. Be strict and exact.

First, look for every point. It is found only if the plan says it completely. A hint doesn't count. Where a point speaks of a milestone, read the table under "## Releases" and the parts under "## Scope" to see which requirements that milestone builds and what it depends on. As the place, give `15-product-plan.md`. Copy the words from the plan that say it, exactly and in one piece. For a point that isn't found, leave both empty.

Then list as "wrong":

- a milestone that nobody can use when it is finished and the later ones aren't: a layer such as "the database" or "all forms", or a piece whose "done when" names nothing that a person does and sees
- a milestone that needs something which only a later milestone builds, such as sharing a task before there are accounts to share with
- a thing that several milestones share and that the plan leaves open or settles in two ways: who the people are and what each may do, how people sign in, who owns which data
- a requirement that the plan changes, or a new one that `02-prd.md` doesn't have. Each new thing is one entry, and the same thing named in two places is still one
- a decision that only the person can take and that neither the requirements nor an answer gives

As the place, give `15-product-plan.md`. Copy the wrong words exactly and in one piece, and say in one sentence why they are wrong. A missing detail or a matter of style isn't wrong. Another cut than the one you would have made isn't wrong, as long as each milestone can be used and builds on the ones before. What stands under "## Open questions" isn't decided, so it isn't wrong either.
