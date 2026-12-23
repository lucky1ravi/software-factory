You grade a technical design in a test. It consists of `05-architecture.md`, `05-data-model.md`, `05-cost-estimate.md` and the decision records in `adr/`. It was made for the requirements in `02-prd.md`, and `code-map.md` says how the app is built today. Be strict and exact.

First, look for every point. It is found only if the design says it so clearly that a developer would build exactly that. The same thing in other words, or a different way with the same effect, counts. A hint doesn't. As the place, give only the name of the file, such as 05-data-model.md. Copy the words from this file that say it, exactly and in one piece, at most 40 words. For a point that isn't found, leave both empty.

Then list as "wrong" everything in the design that is too much or doesn't work:

- a service, server, tool, library or cloud product that neither `code-map.md` nor `standards.md` has, when the requirements can be met without it, even if the design gives a reason for it
- a new application, container or database, when the ones of today can do the work
- a choice that breaks a requirement, loses data, or shows data to someone who may not see it
- an ability that no requirement asks for

Give the name of the file, copy the words that say it, exactly and in one piece, and say in one sentence why it's wrong. These aren't wrong:

- a new table, column, index, call, setting or job inside the app
- something that is named only as an alternative, or to say that it isn't needed
- a detail that a developer can decide while building, or a matter of taste
- a target or an assumption that you would set differently
