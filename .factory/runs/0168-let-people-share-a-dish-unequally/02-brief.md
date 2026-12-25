# Unequal shares of a dish

## Goal
The bill keeper can give each person on a dish a number of shares, so that someone who ate more pays more of that dish. Dishes left at 1 share each are split equally, as now.

## What we know
- Each person on a dish has a number of shares, for example Asha 2, Ravi 1 (request).
- It starts at 1 for everyone, so equal sharing works as it does now (request).
- Bills already saved on a phone must open exactly as before, with the same amounts (request).
- All names and amounts are made up (request).
- Today a dish is split equally among those ticked, and at least one person must be ticked to save it (code map).
- Today amounts that don't divide evenly are settled so that the paise add up to the grand total: leftover paise go to the largest remainders, ties to the person added first. This can stay for shares (code map).
- The bill is kept only in the browser on the phone, and nothing typed is sent anywhere (code map).

## Decisions
1. Shares are whole numbers from 1 to 20. To leave someone out, you untick them, as now.
2. A dish whose people have different shares shows every sharer's name with their number, such as "Asha ×2, Ravi ×1", even with more than 6 people. Dishes with equal shares look as they do now.
3. In "Who pays what", only the amounts change.
4. A person who is unticked and ticked again before saving has 1 share.
