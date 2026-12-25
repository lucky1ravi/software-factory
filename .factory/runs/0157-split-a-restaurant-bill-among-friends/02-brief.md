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

## Questions
1. How are tax and tip worked out? (suggested: both are percentages of the food total, so the tip is not charged on tax; each person bears them in proportion to their food)
2. How exact are the amounts? (suggested: to the paisa; leftover paise go one each to the people whose shares lost most in rounding down, ties to the name added first)
3. How is a shared dish divided? (suggested: equally among the people ticked for it)
4. Can names and dishes be changed or removed later? (suggested: yes, both; removing a person also unticks them, and no shares are shown while any dish has nobody ticked)
5. What happens on "Clear"? (suggested: after a confirmation, all names, dishes, tax and tip are erased for good; only one bill is kept at a time)
6. What does the result show? (suggested: each person's name and amount, plus the bill's food total, tax, tip and grand total)
7. Which entries are accepted? (suggested: up to 20 people with different names and 100 dishes; price ₹0.01 to ₹1,00,000; tax and tip 0 to 100%, up to 2 decimals, starting at 0)
8. Are other charges needed, such as a discount or a service charge? (suggested: no, only tax and tip)
9. Must the page open without internet? (suggested: no; it needs internet to open, and once open it keeps working without it)
10. Which devices must it work on? (suggested: phones from 360 px wide, in current Chrome and Safari; English only)
