# Data: Bill Splitter

## Tables
There is no database. The browser's local storage has one entry with the key `bill-splitter.bill`. Its value is the whole bill as one JSON text. No entry means an empty bill.

### bill (new)
| Field | Type | Rules |
| --- | --- | --- |
| people | List of person | 0 to 20, in the order in which they were added |
| dishes | List of dish | 0 to 100, in the order in which they were added |
| tax | Whole number | Hundredths of a percent, 0 to 10000. 5% is 500. Starts at 0 |
| tip | Whole number | Same as tax |

### person (new, inside bill)
| Field | Type | Rules |
| --- | --- | --- |
| id | Whole number from 1 | Different for each person on the bill. A new person gets the highest number plus 1 |
| name | Text | 1 to 30 characters, without spaces at the ends. No two are the same when capitals are ignored |

### dish (new, inside bill)
| Field | Type | Rules |
| --- | --- | --- |
| name | Text | 1 to 40 characters, without spaces at the ends. Two dishes may have the same name |
| price | Whole number | Paise, 1 to 10000000 |
| who | List of person ids | Each one is on the bill and appears once. Empty only after a person was removed |

Example: `{"people":[{"id":1,"name":"Asha"}],"dishes":[{"name":"Paneer","price":30000,"who":[1]}],"tax":500,"tip":1000}`

Shares and totals aren't saved. They are worked out each time from the bill. When the page opens, it checks the saved text against all the rules above. If one is broken, the text counts as unreadable (REQ-13.c).

## Migration
1. Nothing to move: this is the first version, so no phone has a saved bill. The entry appears with the first accepted change. There is no old version that could run at the same time.

## Going back
There is no earlier version to go back to. If the page is taken offline, bills stay on the phones but can't be opened until the page is back at the same address.

## Personal data
- Friends' names, what they ate and what they pay. This is only on the bill keeper's phone, and we never receive it.
- Anyone who can use the unlocked phone and its browser can read it. There is no sign-in.
- Who may delete it: the bill keeper, with "Clear" after a confirmation. This erases the whole bill at once. It can't be brought back, as the requirements ask.
- Removing one person or one dish also can't be undone and has no confirmation, as the requirements say. The bill keeper can enter it again.
- Tests use made-up names in their own browser, on the test address. They can't reach a bill on anyone's phone.
