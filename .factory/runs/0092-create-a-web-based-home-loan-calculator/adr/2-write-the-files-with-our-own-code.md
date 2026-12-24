# 2. The page writes the PDF and Excel files with our own code

Status: proposed

## Context
REQ-9 and REQ-10 ask for a PDF and an Excel file. Both are small and fixed: a title, one sentence, six values and a table of 1 to 30 rows with four columns. Our standards name no tool for making such files in a browser. The PDF needs the ₹ sign, which the fonts built into PDF viewers don't have.

## Decision
The file writer is our own code inside the page.
- **PDF:** one A4 page of text and lines with a built-in font. The ₹ sign is one small drawing inside the file, linked to its character.
- **Excel:** an `.xlsx` file is a zip with a few small text files. We write these and pack them without compression.

Neither file holds a date or time. The code does only what these two files need. It isn't a general tool.

If a file fails the check in the named viewers and can't be corrected, we come back to this decision and choose a library.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Our own code (chosen) | US$ 0 | A mistake in the file may show in only some viewers | Chosen |
| One library for PDF and one for Excel, in the browser | US$ 0 | Two outside packages to choose, check and update. The page gets larger | Proven with many viewers, and the better choice if the files grow. The PDF would still need an added font for ₹. I couldn't check here which packages exist and are maintained, so I name none |
| The browser's print window with "Save as PDF", and a CSV file for Excel | US$ 0 | Looks different in each browser | Least code, but it misses the requirements: printing isn't a download, and CSV isn't an Excel file |

## Consequences
- Good: no outside package handles the figures or needs security updates, and the page stays small.
- Good: tests can read the text of both files without extra tools.
- Bad: we have to maintain code for two file formats, a few hundred lines by my estimate.
- Bad: automatic tests don't prove that every viewer opens the files. A person must open them in the named viewers before go-live, and again when the file writer changes.
- Bad: other languages, pictures or tables longer than one page would need more code. A library would then be better.
