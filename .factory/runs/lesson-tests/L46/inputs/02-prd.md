# Unequal shares of a dish

## Goal
The bill keeper can give each person on a dish a number of shares, so that someone who ate more pays more of that dish. Dishes left at 1 share each are split equally, as now.

## Users
- Bill keeper: the person holding the phone. Sets and changes the numbers of shares and reads what each person pays. There are no other roles.

## Requirements

### REQ-1: Give shares on a dish
The bill keeper can give each ticked person a number of shares when adding or changing a dish. The numbers belong to that dish only and are kept with the bill.
- Source: 00-request.md, "I want to give each person on a dish a number of shares (for example Asha 2, Ravi 1)."
- Suggested: on a phone screen 360 px wide, every name and number on the dish sheet can be read and changed without scrolling sideways, and "Save dish" and "Cancel" can be reached
- Screen: yes
- REQ-1.a: Given Asha and Ravi are ticked on a new dish, when the bill keeper gives Asha 2, leaves Ravi at 1, saves and reloads the page, then changing that dish shows Asha 2 and Ravi 1.
- REQ-1.b: Given a saved dish with Asha 2 and Ravi 1, when the bill keeper changes Asha to 3 and cancels, then the dish keeps Asha 2 and Ravi 1 and the amounts do not change.
- REQ-1.c: Given two dishes shared by Asha and Ravi, when the bill keeper gives Asha 2 on the first dish, then both still have 1 on the second dish.
- REQ-1.d: Given the bill was saved in another tab after this tab last showed it, when the bill keeper saves new numbers in this tab, then the newer bill is shown, the new numbers are dropped and the page says so.
- REQ-1.e: Given a screen 360 px wide and a dish sheet with 20 people with names of 30 characters, all ticked, when the bill keeper reads and changes their numbers, then every name and number can be read and changed without scrolling sideways, and "Save dish" and "Cancel" can be reached.

### REQ-2: Allowed numbers of shares
A number of shares is a whole number from 1 to 20. A person is left out of a dish by unticking them.
- Source: 00-answers.md, "To leave someone out, you untick them, as now. (suggested: whole numbers from 1 to 20)"
- Suggested: a number that is not allowed can be entered and is not changed to another one; on "Save dish" saving is refused, the sheet stays open, a message says that 1 to 20 is allowed and the earlier dish stays
- Screen: yes
- REQ-2.a: Given two ticked people, when the bill keeper gives one 1 and the other 20 and saves, then the dish is saved with those numbers.
- REQ-2.b: Given a ticked person on a dish, when the bill keeper enters 0, 21, 1.5, -1, letters or nothing as their number and taps "Save dish", then saving is refused, the sheet stays open with a message that 1 to 20 is allowed, and the dish list and amounts do not change.

### REQ-3: Start at 1 share
Each person on a dish starts with 1 share. A person who is unticked and ticked again before saving is back at 1.
- Source: 00-request.md, "It starts at 1 for everyone, so equal sharing works as it does now."
- Source: 00-answers.md, "What is their number? (suggested: 1)"
- Screen: yes
- REQ-3.a: Given a new dish, when the bill keeper ticks Asha and Ravi and saves without touching any number, then each has 1 share and the dish is split equally.
- REQ-3.b: Given a dish where Asha has 2, when the bill keeper unticks Asha and ticks her again before saving, then her number is 1.

### REQ-4: Split a dish by shares
Each ticked person bears the part of the dish price that their number is of all the numbers on that dish. Tax and tip follow each person's food, as now.
- Source: 00-request.md, "Sometimes one person eats more."
- Source: 00-answers.md, "(suggested: No, only the amounts change)"
- Screen: yes
- REQ-4.a: Given one dish of ₹300.00 with Asha 2 and Ravi 1, tax 10% and tip 5%, when the bill keeper reads "Who pays what", then Asha pays ₹230.00, Ravi pays ₹115.00 and the total is ₹345.00.
- REQ-4.b: Given one dish of ₹100.00 with Asha 2 and Ravi 1 and no tax or tip, when the amounts are worked out, then Asha pays ₹66.67, Ravi pays ₹33.33 and together they pay ₹100.00.
- REQ-4.c: Given one dish of ₹0.02 where Asha, added first, has 3 and Ravi has 1, when the amounts are worked out, then Asha pays ₹0.02 and Ravi pays ₹0.00.
- REQ-4.d: Given a dish where Asha and Ravi both have 5, when the amounts are worked out, then they are the same as with 1 each.
- REQ-4.e: Given one dish of ₹400.00 with Asha 2, Ravi 1 and Meena 1 and no tax or tip, when Meena is removed from the bill, then Asha keeps 2 and Ravi keeps 1, and they bear ₹266.67 and ₹133.33.

### REQ-5: Show shares in the dish list
A dish whose sharers have different numbers shows every sharer's name with their number in the dish list, such as "Asha ×2, Ravi ×1", even with more than 6 people. A dish whose sharers all have the same number looks as it does now.
- Source: 00-answers.md, "every sharer's name with their number"
- Source: 00-answers.md, "even with more than 6 people. Dishes with equal shares look as they do now."
- Suggested: on a phone screen 360 px wide, a long list of names wraps so that every name and number can be read without scrolling sideways
- Screen: yes
- REQ-5.a: Given a dish with Asha 2 and Ravi 1, when the bill keeper looks at the dish list, then the dish shows "Asha ×2, Ravi ×1".
- REQ-5.b: Given 7 people who all share a dish, one with 2 and six with 1, when the bill keeper looks at the dish list, then all 7 names are shown with their numbers instead of "All 7 people".
- REQ-5.c: Given 7 people who all share a dish with 2 each, when the bill keeper looks at the dish list, then the dish shows "All 7 people" and no numbers.
- REQ-5.d: Given a screen 360 px wide and 20 people with names of 30 characters on a dish with different numbers, when the bill keeper looks at the dish list, then every name and number can be read without scrolling sideways.

### REQ-6: Open saved bills as before
A bill saved on a phone before this change opens with the same people, dishes, tax, tip and amounts. Everyone ticked on its dishes has 1 share.
- Source: 00-request.md, "Bills already saved on a phone must open exactly as before, with the same amounts."
- Screen: yes
- REQ-6.a: Given a bill saved before this change, when the page is opened after the change, then the people, the dish list, tax, tip and every amount are the same as before, and no message about unreadable data appears.
- REQ-6.b: Given such a bill, when the bill keeper opens one of its dishes to change it, then every ticked person has 1 share.
- REQ-6.c: Given such a bill, when the bill keeper gives a person 2 shares on one dish, saves and reloads, then that number is kept and the other dishes are still split equally.

## Must stay the same
- At least one person must be ticked to save a dish, and "Who pays what" shows no shares while any dish has nobody ticked.
- "Who pays what" looks as it does now; only the amounts follow the shares.
- Leftover paise go one each to the largest remainders, ties to the person added first, and the amounts add up to the grand total.
- Tax and tip are each a percent of the food total, borne in proportion to each person's food.
- The limits of 20 people, 100 dishes, name lengths, price, tax and tip.
- Removing a person unticks them from every dish. Renaming a person does not change their numbers of shares.
- "Clear" erases the whole bill, the numbers of shares included.
- Unreadable saved data gives an empty bill and a message. If saving is refused, the page says the bill will not be kept and works in memory.
- The open page works without internet.
- The only new data kept is the number of shares for each person on a dish, needed to work out the amounts (P1). It stays in the browser on the phone and nothing is sent anywhere (P9). The bill keeper can see and correct it by changing the dish and erase it with "Clear" (P4).
- Tests and examples use made-up names and amounts only (P10).

## Out of scope
- Half shares or other fractions, and 0 shares.
- Splitting a dish by typed amounts or percentages.
- Showing shares or a breakdown by dish in "Who pays what".
- A new privacy notice: the footer that says the bill stays on the phone is not changed.

## Later
None

## Changes
- Review 1 (REQ-1): added a "Suggested" line and REQ-1.e for the dish sheet on a 360 px wide screen.
- Review 2 (REQ-2): the "Suggested" line and REQ-2.b now both say that a wrong number can be entered, saving is refused, the sheet stays open and a message says that 1 to 20 is allowed.
