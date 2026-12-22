# Notes on the prototype

## What I chose
- Name, look and data: "Birchwood Lettings", one deep green, flats in York and Leeds, drawn photos. All made up. "Today" is Tuesday 22 December 2026, 14:00.
- 12 sample flats, 9 of them free, instead of about 60. The list is one page with no page numbers, so every free flat can be reached.
- The visit form is on the flat's page. Days are a list from today for five weeks; times are every half hour from 9:00 to 18:00.
- On a phone, an "Ask for a visit" button under the rent jumps to the form.
- Sorting changes the list at once; the four search entries apply with "Search".
- Office pages open on "Visit requests". A change of mark is saved as soon as it's chosen.
- A late request has a red frame and the words "Late: still “new” after 2 working days".
- Bedrooms, deposit and size must be more than 0, like the rent.
- "Add photo" adds a drawn picture instead of opening the phone's photos, and photos can be removed.
- To see the 15-photo limit: change "Foundry Point 21", which has 15, and press "Add photo".
- Sign-in in the prototype: gemma@, marcus@ or aisha@birchwood.example with any password of 8 or more characters. The sign-in screen comes filled in.
- Date fields are the browser's own, so their format follows the device's language. The build should decide whether that is enough for "English only".

## Not in the prototype
- REQ-11: the email to the visitor happens in the background.
- REQ-12: the email to the office happens in the background.
- REQ-16: deletion after 6 months happens in the background.

## Changes
- First version.
- "Remove" now takes away the photo it stands under, also in the saved flat and on its page.
- The name is now "Birchwood Lettings" in the header, page title and sample email addresses.
