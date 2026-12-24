# Review of the prototype

## Issues

### 1. Suggestion: The dashboard can look as if the old figures were removed
- About: REQ-7
- Screen: dashboard, dashboard-empty
- Problem: Only the new counts are drawn, and nothing on the page says that the existing numbers, charts and advice stay. A client may ask where they went.
- Fix: Add one plain line or an empty box that says the existing figures and charts stay as today.

### 2. Suggestion: "Reconnect" can be read as a new button of the app
- About: REQ-1
- Screen: ask-offline
- Problem: REQ-1.d says what the page shows after reconnecting, but doesn't ask for a button. In the prototype, the button stands for the connection coming back.
- Fix: Label it as a step of the prototype, for example "Sample: connection comes back".

### 3. Suggestion: The "too late" example is hard to believe
- About: REQ-1
- Screen: ask-late
- Problem: The token is third in line with 25 minutes to wait, and then its visit is already completed.
- Fix: Start this example from a token that is next in line.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| token | in | REQ-1: the customer's own token, from which they cancel |
| ask | in | REQ-1, REQ-2, REQ-3 |
| ask-long | in | REQ-2.b |
| ask-offline | in | REQ-1.d |
| ask-late | in | REQ-1.e |
| cancelled | in | REQ-1.a, REQ-1.b |
| dashboard | in | REQ-7, REQ-8 |
| dashboard-empty | in | REQ-7.b |
| counter | in | REQ-6 and REQ-8: staff see no notes, reasons or counts |
