# Review of the requirements

## Issues

### 1. Suggestion: Say whether a skipped token counts as a person ahead
- About: REQ-1
- Line: 02-prd.md, "held, called and served ones don't count"
- Problem: The map lists SKIPPED as its own state and says that a skipped token goes to the end. People who join later may have it ahead of them, and the line counts only "waiting tokens".
- Fix: Add to the "Suggested" line that a skipped token counts for those behind it if it will be called before them.

### 2. Suggestion: Make visible that the browser alert for a near turn goes away
- About: REQ-2, REQ-3
- Line: 02-prd.md, "The new reminder takes the place of the message that the app sends today when the turn is near."
- Line: code-map.md, "in the app and in the browser, for example when the turn is near"
- Problem: Both rules follow the answers, but together they mean that customers no longer get the browser alert that they get today when their turn is near.
- Fix: State this consequence in one sentence in REQ-2, so that the person sees it when approving.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request and answer 1 ask for it, with the fixed number from answer 3 |
| REQ-2 | in | Answer 1: it replaces today's "near" message |
| REQ-3 | in | The person's reply to question 2: in the app only |
| REQ-4 | in | Answer 3: once for each token |
| REQ-5 | in | Answer 3: once more after a skip or transfer |
| REQ-6 | in | Answer 3: no reminder while held |
| REQ-7 | in | Answer 4 |
| REQ-8 | in | Answer 4: only that customer sees it |
| REQ-9 | in | Answer 5 |
| REQ-10 | in | Answer 5 |
