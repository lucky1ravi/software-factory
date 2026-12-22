# Notes on the prototype

## What I chose
- Company, people, vendors and homes are made up. Ratings started on Dec 1, 2026 in the sample data.
- Home ratings are on the resident's "My home" page. Vendor ratings are on the repair (resident), "Vendors" (owner, staff).
- Staff read and hide home comments on a new page, "Home ratings", and vendor comments on the vendor's page.
- Owners get two menu items, "Ratings" and "Vendors". The other menu names are assumed.
- "Property manager" also stands for the company administrator and the broker. "Accountant" also stands for the leasing agent.
- Hiding a comment takes one click, with no confirmation, because showing it again is for later.
- If a resident rated the vendor before, closing a repair shows that rating filled in. With no stars and no comment, the repair closes without a rating.
- The public site shows no filters, question, tour or apply buttons here. They stay as they are today.
- A paused home (Maple Court, Unit 2 has a rating) is simply not on the public site.
- No vendor screen: vendors get nothing new.
- The list of screens is full (20), so the accountant's vendor pages open from the accountant's "Vendors" list and have no entry of their own.

## Not in the prototype
- REQ-11: a rule about access. The resident's screens show only the resident's own ratings.
- REQ-15: vendors find no way to rate, so there is nothing to show.
- REQ-16: the same in every plan.
- REQ-17: a rule about the first day.
- REQ-4.f and REQ-14.f: the entries go into the existing audit log, which is not drawn.

## Changes
- First version.
- The menu item of the page you're on ("My home", "Repairs", "Ratings", "Vendors", "Home ratings", and "Homes" on the public site) is no longer a link, because clicking it did nothing. It looks marked as before.
- Vendor comments and "Home ratings" show comments without the stars of single ratings. "Home ratings" leaves out ratings without a comment.
- The accountant now has the same vendor list as the property manager, and opens each vendor from it, still without comments.
- Removed the "Sponsored" label from Birch House, Unit B.
- The public site's logo is at the left edge, with the icon next to the name.
