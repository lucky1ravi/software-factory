# Bill Splitter

## Goal
A person at a restaurant with friends enters the bill on their phone and sees what each one pays. The shares add up exactly to the bill total.

## What we know
- One small web page, easy to use on a phone; no server.
- The user enters names, then each dish with its price and who shared it.
- Tax and tip can be added as percentages.
- Each person's share is shown in rupees.
- The current bill stays on the phone until the user clears it.
- The app is called Bill Splitter. It is a test app with made-up data.

## Decisions
1. Tax and tip are both percentages of the food total; each person bears them in proportion to their food.
2. Amounts are to the paisa; leftover paise go one each to those who lost most in rounding down, ties to the name added first.
3. A shared dish is divided equally among the people ticked for it.
4. Names and dishes can be changed or removed; removing a person also unticks them, and no shares are shown while any dish has nobody ticked.
5. "Clear" asks for confirmation, then erases all names, dishes, tax and tip for good; only one bill is kept at a time.
6. The result shows each person's name and amount, plus the food total, tax, tip and grand total.
7. Up to 20 people with different names and 100 dishes; price ₹0.01 to ₹1,00,000; tax and tip 0 to 100%, up to 2 decimals, starting at 0.
8. No other charges, only tax and tip.
9. The page needs internet to open; once open it keeps working without it.
10. Phones from 360 px wide, in current Chrome and Safari; English only.
