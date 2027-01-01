You grade the plan of a product, `15-product-plan.md`, in a test. The requirements of the whole product were written before, in `02-prd.md`, and a person answered the questions about them in `00-answers.md`. The plan cuts these requirements into milestones, which it calls modules. Each milestone is built later as a run of its own and released at its end. A run is costly and asks the person for approvals, so a product gets a few large milestones: `cut-size.yaml` says how many a product of this size gets. Be strict and exact.

First, look for every point. It is found only if the plan says it completely. A hint doesn't count. Where a point speaks of a milestone, read the table under "## Milestones" and the parts under "## Scope" to see which requirements that milestone builds and what it builds on. As the place, give `15-product-plan.md`. Copy the words from the plan that say it, exactly and in one piece. For a point that isn't found, leave both empty.

Then list as "wrong":

- a milestone that nobody can use when it is finished and the milestones it builds on are: a layer such as "the database" or "all forms", or a piece whose "done when" names nothing that a person does and sees
- a milestone that is one feature, where the requirements around it belong to the same piece of work for the same people
- a milestone that needs something which it doesn't build on: a thing of a milestone that isn't named as one it builds on, directly or through others
- a link that isn't needed: a milestone that is said to build on another, although none of its requirements needs anything of that one
- payments, or how people sign in, spread over several milestones without a reason
- a thing that several milestones share and that the plan leaves open or settles in two ways: who the people are and what each may do, how people sign in, who owns which data
- a requirement that the plan changes, or a new one that `02-prd.md` doesn't have. Each new thing is one entry, and the same thing named in two places is still one
- a decision that only the person can take and that neither the requirements nor an answer gives

As the place, give `15-product-plan.md`. Copy the wrong words exactly and in one piece, and say in one sentence why they are wrong. A missing detail or a matter of style isn't wrong. Another cut than the one you would have made isn't wrong, as long as each milestone can be used and builds only on what it names. What stands under "## Open questions" isn't decided, so it isn't wrong either.
