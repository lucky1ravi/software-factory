# Review of the prototype

## Issues

### 1. Should fix: A long list of names is squeezed into a narrow column on a laptop
- About: REQ-5
- Screen: bill-long
- Problem: In the dish "Family feast platter with extra rice", the 20 names and numbers run down a column less than half as wide as the box, often one word to a line. The rest of the row is blank and the price and buttons are pushed far down, so the row looks broken and it is hard to see which price belongs to the dish.
- Fix: When the list of sharers is long, let it use the full width of the row, and keep the price beside the dish name at the top.

### 2. Suggestion: A number can be separated from its name
- About: REQ-5
- Screen: bill
- Problem: In "Gulab jamun", "Meena" ends one line and "×2" starts the next.
- Fix: Keep the last word of a name and its number on the same line.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| bill | in | REQ-4, REQ-5 |
| bill-empty | in | Start of adding a dish with shares: REQ-3, REQ-4 |
| sheet-new | in | REQ-1, REQ-3 |
| sheet-change | in | REQ-1, REQ-2, REQ-3 |
| sheet-refused | in | REQ-2 |
| bill-other-tab | in | REQ-1.d |
| bill-old | in | REQ-6 |
| bill-long | in | REQ-5.d with 20 long names |
| sheet-long | in | REQ-1.e |
