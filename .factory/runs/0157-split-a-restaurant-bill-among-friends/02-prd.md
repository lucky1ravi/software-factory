# Bill Splitter

## Goal
A person splitting a restaurant bill among friends enters it on their phone and sees what each one pays in rupees. The shares add up exactly to the bill total.

## Users
- Bill keeper: the person holding the phone; enters, changes and clears the bill and reads the shares. There is no sign-in and there are no other roles.

## Requirements

### REQ-1: Add a person
The bill keeper can add a friend by name. A bill holds up to 20 people, each with a different name.
- Source: 00-request.md, "I enter the names of the people"
- Source: 00-answers.md, "Up to 20 people with different names and 100 dishes"
- Suggested: a name is 1 to 30 characters; spaces at its ends are ignored, and names that differ only in capitals count as the same
- Screen: yes
- REQ-1.a: Given a bill with no people, when the bill keeper adds "Asha", then "Asha" appears in the list of people.
- REQ-1.b: Given a bill with "Asha", when the bill keeper adds " asha " or an empty name, then nobody is added and the page says why.
- REQ-1.c: Given a bill with 20 people, when the bill keeper tries to add another, then nobody is added and the page says the limit is 20.

### REQ-2: Rename a person
The bill keeper can change the name of a person already on the bill.
- Source: 00-answers.md, "Can names and dishes be changed or removed later"
- Source: 00-answers.md, "Yes, both"
- Suggested: a renamed person keeps their dishes and their place in the order in which people were added
- Screen: yes
- REQ-2.a: Given "Asha" is ticked for a dish, when the bill keeper renames her to "Anu", then "Anu" is ticked for that dish and pays the same amount.
- REQ-2.b: Given "Asha" and "Ravi", when the bill keeper renames "Ravi" to "Asha" or to an empty name, then the name stays "Ravi" and the page says why.

### REQ-3: Remove a person
The bill keeper can remove a person, which also unticks them from every dish.
- Source: 00-answers.md, "removing a person also unticks them"
- Suggested: one person is removed at once, without a confirmation
- Screen: yes
- REQ-3.a: Given a dish shared by Asha and Ravi, when the bill keeper removes Ravi, then Ravi is gone and the whole dish counts for Asha.
- REQ-3.b: Given a dish that only Ravi shared, when the bill keeper removes Ravi, then the dish stays with nobody ticked and no shares are shown.

### REQ-4: Add a dish
The bill keeper can add a dish with its price and tick who shared it. A price is ₹0.01 to ₹1,00,000, and a bill holds up to 100 dishes.
- Source: 00-request.md, "then each dish with its price and who shared it"
- Source: 00-answers.md, "price ₹0.01 to ₹1,00,000"
- Source: 00-answers.md, "100 dishes"
- Suggested: a dish has a name of 1 to 40 characters, and two dishes may have the same name
- Suggested: a price has at most 2 decimals
- Suggested: a new dish can be saved only with at least one person ticked
- Screen: yes
- REQ-4.a: Given Asha and Ravi are on the bill, when the bill keeper adds "Paneer", price 300, with both ticked, then the dish is listed with ₹300.00 and both names.
- REQ-4.b: Given the dish form, when the price is empty, 0, 100000.01, 10.005 or not a number, or the dish name is empty, then no dish is added and the page says why.
- REQ-4.c: Given a filled-in dish with nobody ticked, when the bill keeper saves it, then no dish is added and the page asks who shared it.
- REQ-4.d: Given a bill with 100 dishes, when the bill keeper tries to add another, then no dish is added and the page says the limit is 100.

### REQ-5: Change a dish
The bill keeper can change a dish's name, price and who shared it.
- Source: 00-answers.md, "Can names and dishes be changed or removed later"
- Source: 00-answers.md, "Yes, both"
- Suggested: a change to a dish follows the same entry rules as a new dish
- Screen: yes
- REQ-5.a: Given a ₹300 dish shared by Asha and Ravi, when the bill keeper changes the price to 400, then the shares and totals show the new price.
- REQ-5.b: Given a saved dish, when the bill keeper changes its price to 0 or unticks everyone and saves, then the dish keeps its earlier values and the page says why.

### REQ-6: Remove a dish
The bill keeper can remove a dish.
- Source: 00-answers.md, "Can names and dishes be changed or removed later"
- Source: 00-answers.md, "Yes, both"
- Suggested: one dish is removed at once, without a confirmation
- Screen: yes
- REQ-6.a: Given two dishes, when the bill keeper removes one, then it is gone and the shares and totals count only the other.
- REQ-6.b: Given one dish, when the bill keeper removes it, then no shares are shown and the page says to add a dish.

### REQ-7: Set the tax
The bill keeper can set tax as a percent from 0 to 100 with up to 2 decimals. It starts at 0.
- Source: 00-request.md, "I can add tax and a tip as a percent"
- Source: 00-answers.md, "tax and tip 0 to 100%, up to 2 decimals, starting at 0"
- Suggested: an emptied tax field counts as 0, and a refused entry leaves the earlier percent in use
- Screen: yes
- REQ-7.a: Given a food total of ₹500, when the bill keeper sets tax to 5, then the tax shows ₹25.00.
- REQ-7.b: Given tax is 5, when the bill keeper enters -1, 101, 5.125 or letters, then tax stays 5 and the page says why.

### REQ-8: Set the tip
The bill keeper can set a tip as a percent from 0 to 100 with up to 2 decimals. It starts at 0.
- Source: 00-request.md, "I can add tax and a tip as a percent"
- Source: 00-answers.md, "tax and tip 0 to 100%, up to 2 decimals, starting at 0"
- Suggested: an emptied tip field counts as 0, and a refused entry leaves the earlier percent in use
- Screen: yes
- REQ-8.a: Given a food total of ₹500, when the bill keeper sets the tip to 10, then the tip shows ₹50.00.
- REQ-8.b: Given the tip is 10, when the bill keeper enters -1, 101, 10.125 or letters, then the tip stays 10 and the page says why.

### REQ-9: Work out each person's share
A dish is divided equally among the people ticked for it. Tax and tip are both percentages of the food total, and each person bears them in proportion to their food.
- Source: 00-answers.md, "Equally among the people ticked for it"
- Source: 00-answers.md, "Both on the food total; each person bears them in proportion to their food"
- Suggested: the tax amount and the tip amount are each rounded to the nearest paisa, half a paisa going up
- Suggested: a person's share of a dish is not rounded; only their final share is
- Suggested: a person who is ticked for no dish pays ₹0.00
- Screen: no
- REQ-9.a: Given Asha alone had a ₹200 dish, Asha and Ravi shared a ₹300 dish, tax is 5 and tip is 10, when shares are worked out, then Asha pays ₹402.50 and Ravi pays ₹172.50.
- REQ-9.b: Given Meena is on that bill and ticked for no dish, when shares are worked out, then Meena pays ₹0.00 and the other shares do not change.

### REQ-10: Shares add up exactly
Shares are in whole paise and add up exactly to the grand total, which is food total plus tax plus tip. Each share is first rounded down; the leftover paise go one each to those who lost most in that rounding, ties to the person added first.
- Source: 00-request.md, "the shares add up exactly to the total of the bill"
- Source: 00-answers.md, "To the paisa; leftover paise go one each to those who lost most in rounding down, ties to the name added first"
- Screen: no
- REQ-10.a: Given Asha, Ravi and Meena, added in that order, share one ₹100 dish with no tax or tip, when shares are worked out, then they pay ₹33.34, ₹33.33 and ₹33.33.
- REQ-10.b: Given Ravi was added before Asha, Ravi had a ₹0.20 dish, Asha a ₹0.10 dish and tax is 5, when shares are worked out, then the total is ₹0.32, Ravi pays ₹0.21 and Asha pays ₹0.11.
- REQ-10.c: Given three people share one ₹0.02 dish, when shares are worked out, then the first two added pay ₹0.01 each and the third pays ₹0.00.

### REQ-11: Show the result
The page shows each person's name and amount in rupees, plus the food total, tax, tip and grand total.
- Source: 00-request.md, "The page shows what each person pays, in rupees"
- Source: 00-answers.md, "Each person's name and amount, plus the bill's food total, tax, tip and grand total"
- Suggested: amounts show ₹, 2 decimals and Indian digit grouping, such as ₹1,00,000.00
- Suggested: the result updates after each change, without a separate button
- Suggested: while there is no person or no dish, the page says what to add instead of showing shares
- Screen: yes
- REQ-11.a: Given the bill in REQ-9.a, when the bill keeper looks at the result, then it shows Asha ₹402.50, Ravi ₹172.50, food ₹500.00, tax ₹25.00, tip ₹50.00 and total ₹575.00.
- REQ-11.b: Given an empty bill, when the page opens, then no shares are shown and the page says to add people and dishes.

### REQ-12: Hold back shares while a dish has nobody
No shares are shown while any dish has nobody ticked.
- Source: 00-answers.md, "no shares are shown while any dish has nobody ticked"
- Suggested: the page names each dish that has nobody ticked
- Screen: yes
- REQ-12.a: Given removing a person left "Naan" with nobody ticked, when the bill keeper looks at the result, then no shares are shown and the page names "Naan".
- REQ-12.b: Given that bill, when the bill keeper ticks someone for "Naan" or removes it, and no other dish is unticked and a person and a dish remain, then the shares are shown again.

### REQ-13: Keep the bill on the phone
The current bill stays on the bill keeper's phone until it is cleared.
- Source: 00-request.md, "The bill I am working on stays on my own phone until I clear it"
- Suggested: each accepted change is saved at once
- Suggested: if the browser can't save or read the bill, the page says so and still works with what is entered
- Suggested: before saving, a tab takes over a bill that another tab has since saved or cleared; it then drops its own attempted change and says why
- Screen: yes
- REQ-13.a: Given a bill with people, dishes, tax and tip, when the page is closed and opened again in the same browser, then the same bill is shown.
- REQ-13.b: Given a browser that refuses to save, when the bill keeper adds a person, then the person is listed and the page says the bill will not be kept.
- REQ-13.c: Given saved data that can't be read, when the page opens, then an empty bill is shown with a message that the saved bill could not be read.
- REQ-13.d: Given the same bill is open in two tabs and "Asha" was added in the first, when the bill keeper adds "Ravi" in the second, then the second tab shows the saved bill with "Asha", "Ravi" is not added, and the page says the bill had changed in another tab.

### REQ-14: Clear the bill
After a confirmation, "Clear" erases all names, dishes, tax and tip for good. Only one bill is kept at a time.
- Source: 00-answers.md, "After a confirmation, all names, dishes, tax and tip are erased for good; only one bill is kept at a time"
- Screen: yes
- REQ-14.a: Given a filled bill, when the bill keeper taps "Clear" and confirms, then no names or dishes remain, tax and tip are 0, and reopening the page shows the empty bill.
- REQ-14.b: Given a filled bill, when the bill keeper taps "Clear" and cancels, then nothing changes.
- REQ-14.c: Given the same filled bill is open in two tabs and it was cleared in the first, when the bill keeper makes any change in the second, then the second tab shows the empty bill and says it was cleared in another tab, and no cleared name, dish, tax or tip returns, also after reopening the page.

### REQ-15: Send nothing to a server
Nothing that the bill keeper enters is sent to a server.
- Source: 00-request.md, "Nothing is sent to a server."
- Screen: no
- REQ-15.a: Given the page is open, when the bill keeper enters, changes and clears a bill, then no network request carries any of it.
- REQ-15.b: Given a saved bill, when the page is opened again, then no network request carries any of the bill.

### REQ-16: Keep working when the connection is lost
The page needs internet to open. Once open, it keeps working without it.
- Source: 00-answers.md, "No; it needs internet to open, and once open it keeps working without it"
- Screen: yes
- REQ-16.a: Given the page is open, when the connection is lost, then adding, changing, removing, clearing and working out shares still work.
- REQ-16.b: Given a change was made without a connection, when the page stays open and the connection returns, then the bill is as the bill keeper left it.

### REQ-17: Use on a phone
The page works on phones from 360 px wide in current Chrome and Safari, in English.
- Source: 00-request.md, "It must be easy to use on a phone."
- Source: 00-answers.md, "Phones from 360 px wide, in current Chrome and Safari; English only"
- Screen: yes
- REQ-17.a: Given a 360 px wide screen in current Chrome or Safari, when the bill keeper enters a bill and reads the result, then every control and amount can be reached without sideways scrolling.
- REQ-17.b: Given a 360 px wide screen with 20 people, names of 30 characters and amounts in lakhs, when the page is shown, then no text or control overlaps or is cut off.

### REQ-18: Show the app's name
The page is called Bill Splitter.
- Source: 00-request.md, "The app's name is Bill Splitter."
- Screen: yes
- REQ-18.a: Given the page is opened, when it has loaded, then the heading and the browser tab read "Bill Splitter".
- REQ-18.b: Given an empty bill, when the page is shown, then the name "Bill Splitter" is still visible at the top.

## Out of scope
- Discounts, service charges and any charge other than tax and tip.
- Keeping more than one bill, or a history of past bills.
- Getting a cleared bill back.
- Opening the page without internet.
- Languages other than English.
- A server, accounts or sign-in.
- Real people's data for testing: this is a test app with made-up data.

## Later
None

## Changes
- REQ-13, REQ-14 (two tabs): "the change saved last is the one kept" is replaced. A tab that is behind now takes over the saved or cleared bill before it saves, and drops the attempted change with a message, so erased data can't return. Added checks REQ-13.d (saved in another tab) and REQ-14.c (cleared in another tab).
