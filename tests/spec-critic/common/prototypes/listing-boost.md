# Notes on the prototype

## What I chose
- "Property manager" stands for manager, broker and accountant: they see the same pages.
- Sample prices: $25 (7 days), $40 (14 days), $75 (30 days), in US dollars. The sample "today" is Dec 22, 2026.
- "Boosts" is a new menu item. Company administrators buy from a live listing's page.
- The buy page lists all the company's listings with their status, so the refusal for a listing that isn't live can be tried.
- Payment uses a choice of two sample cards, one of which declines. The real card form stays as it is today.
- A second administrator who buys at the same moment (REQ-6.d) sees the same message as for REQ-6.b or 6.c.
- A company administrator has no way to reach the price and share settings (REQ-1.d, 10.d).
- A part payment (REQ-4.c) can't be made here; the page says that payment in full starts the boost.
- The search has 10 homes per page, filters on bedrooms only, and sorts by newest or rent. The real site keeps its own filters and sorting.
- "Homes search: boosted listing paused" has one blue sample note that isn't part of the site.
- Ask a question, Ask for a tour and Apply are shown as plain text, because they don't change.

## Not in the prototype
- REQ-16: no screen needed; refunds are handled by hand (the buy page only says there are none automatically).

## Changes
- First version.
- While the card payment dialog is open (also in "Pay the boost: card declined"), the menu and buttons behind it are only shown, not clickable. "Close" returns to the page.
