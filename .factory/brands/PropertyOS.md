# How PropertyOS looks

Taken from its code on 23 December 2026: `frontend/packages/ui` and the page frames in `frontend/apps/shell`.

## Colours

| Use | Colour |
| --- | --- |
| Menu, header, main buttons | `#0F3D3E`, on hover `#165253`, darkest `#082425` |
| Text on the dark green | `#DCEBEA`, and quieter `#9CC3C1` |
| Marked row or chosen item | `#EEF6F5` |
| The one button that matters most on a public page | brick red `#A23E2B`, on hover `#842F20` |
| Page background | `#FAFBFA`, and for quiet areas `#F5F7F6` |
| Lines | `#E8ECEA`, and around fields `#D5DCD9` |
| Text | `#1D2524`, headings `#121817`, quiet text `#66726F` |
| Good, warning, bad | text `#225E44`, `#8A5A13`, `#8C1D17` on `#EEF8F2`, `#FCF6EA`, `#FBEEED` |
| Information | `#2D5579` on `#F0F5FA` |

A company can replace the green with its own colour.

## Type and shape

- Font: Public Sans, and `system-ui` where it isn't installed. Text is 14 px, table text 13 px, and labels above fields 13 px and semi-bold.
- Page titles are 24 px and extra bold, with one grey sentence under them. Panel titles are 15 px and bold.
- Numbers in tables and totals have equal width (`font-variant-numeric: tabular-nums`).
- Corners: 6 px on buttons and fields, 8 px on panels, fully round on status labels.
- Panels are white with a thin line and almost no shadow.

## The app, for staff, owners, residents and vendors

- A dark green menu on the left, 248 px wide. At its top is the logo, and under it a darker box with the company's name. The open item has a brick red bar at its left edge.
- A dark green header, 64 px high, with the company's name, notifications and the person.
- The page is at most 1360 px wide: title and sentence on the left, the page's buttons on the right, then panels.
- Lists are tables with a search field and filters above them. A row opens its details.
- A status is a round label with a dot in front, such as "Live" in green, "Pending" in amber or "Overdue" in red.
- Forms open in a drawer from the right, or in a dialog. The label stands above the field, and the error under it in red.
- An empty list shows an icon, a bold line that says what is missing, and a button that starts it.
- On a phone, the menu is behind a button at the top left, and tables become cards.

## The public homes site

- White header with the logo, the links and a dark green button. Background `#FAFBFA`, at most 1280 px wide.
- Search and filters on top, then cards in three columns, or one on a phone.
- A card: photo in 4:3, the rent in 20 px extra bold with "/mo" in grey, the property's name, the address, then beds, baths and size with small icons.
- Paid homes have a small dark label "Sponsored" on the photo.

## Words

Short and calm, in American English: "Add a property", "No repairs yet". Money as `$1,450`, dates as `Jan 5, 2027`.
