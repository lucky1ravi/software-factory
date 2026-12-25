# Review of the prototype

## Issues

### 1. Suggestion: A number can still be separated from its name
- About: REQ-5
- Screen: bill, bill-other-tab
- Problem: On a laptop, in "Chicken biryani", "Karan" ends one line and "×1" starts the next.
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
