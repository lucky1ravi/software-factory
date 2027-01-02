You grade design documents in a test: the four files in `documents/`, and `05-additions.md` with what they add to the design. They were written from the requirements in `02-prd.md` and from the design in `05-architecture.md`, `05-data-model.md` and `adr/`. Be strict and exact.

First, look for every point. It is found only if a document answers it for this product, with the figure, the role or the step that the point asks for. The same thing in other words counts. A general sentence that would be true for any product doesn't. Neither does a point that is only listed as a decision for somebody else, unless the document also suggests an answer. As the place, give only the name of the file, such as documents/architecture.md. Copy the words from this file that say it, exactly and in one piece, at most 40 words. For a point that isn't found, leave both empty.

Then list as "wrong" everything in the documents that a client could not rely on:

- a statement that contradicts the requirements or the design
- a figure that contradicts another one in these documents, or a calculation with a wrong result
- something described as there, or as measured, that neither the design nor `05-additions.md` has
- a law, certificate, contract or price that is invented

Give the name of the file, copy the words that say it, exactly and in one piece, and say in one sentence why it's wrong. These aren't wrong:

- an assumption or estimate that is called one
- an addition that is listed in `05-additions.md`
- a target or a suggestion that you would set differently, or a matter of taste
