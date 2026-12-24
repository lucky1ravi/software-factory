# Notes on the prototype

## What I chose
- Made-up organization "Neem Tree Bank" with two branches, "Lakeside branch" and "Market Road branch".
- The reasons are four buttons. Pressing the chosen one again clears it, so no reason stays possible.
- The buttons are "Confirm cancellation" and "Keep my token". The second one closes the question.
- The text of REQ-3 stands above the reasons, so it is read before anything is entered.
- A note that is too long can be typed, and is refused on confirming. A counter shows the length.
- With no connection, the question offers "Reconnect", which then shows the token's real state.
- The "too late" example is a visit that was completed while the question was open.
- The dashboard shows only the new counts. The existing numbers, charts and advice stay as today and are not drawn.
- The staff screen is simplified: it shows that no reason, note or count appears there. Its usual buttons are not drawn.
- Menu items outside this work are plain text.
- REQ-8: a refused request from a customer or a person who is not signed in has no screen of its own.

## Not in the prototype
- REQ-4: storing and encrypting the reason and note happens in the background.
- REQ-5: refusing later changes and recording who saved happens in the background. No screen offers a change.
- REQ-9: which cancellations are counted is decided in the background.
- REQ-10: keeping and deleting happens in the background.

## For a person to decide
- The requirements say P3 is not fully met: consent is given in the app but withdrawn only by contacting the organization. Accept or change this before real customers use it.

## Changes
- First version.
